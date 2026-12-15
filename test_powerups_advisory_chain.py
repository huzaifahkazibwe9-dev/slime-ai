#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for powerups.

Uses only in-memory synthetic data. Does not enable gameplay taps, purchases,
or depend on private Level 39 fixtures.
"""

import copy
import unittest

from powerups import POWER_UPS, PowerUpInventory, describe_power_up_use
from occupancy_mask import build_occupancy_mask
import main


class PowerUpsAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.inventory = PowerUpInventory(
            gold=100,
            prices={"magic_glove": 25, "dragon_roar": 40},
            charges={"magic_glove": 2},
            extra_tray_slots=1,
        )
        self.original_inventory = copy.deepcopy(self.inventory)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_powerups_advisory_chain(self):
        """Extend synthetic offline pipeline with power-up description and
        inventory planning chained to occupancy_mask on pure in-memory
        synthetic data. Confirms advisory results (purchase_performed and
        game_action_performed remain False, no gameplay verification claimed),
        inputs not mutated, occupancy provisional. No private fixtures.
        Offline/advisory only.
        """
        # Purchase plan is advisory only
        plan = self.inventory.purchase_plan("magic_glove")
        self.assertTrue(plan["eligible"])
        self.assertEqual(plan["reason"], "AFFORDABLE")
        self.assertFalse(plan["purchase_performed"])
        self.assertEqual(plan["gold"], 100)

        # Use description is advisory only
        use = describe_power_up_use(
            "magic_glove",
            board_circle={"row": 1, "column": 2, "visibility": "unseen"},
        )
        self.assertTrue(use["eligible"])
        self.assertTrue(use["visibility_bypass"])
        self.assertFalse(use["game_action_performed"])
        self.assertEqual(use["effect"], "select_any_board_circle_to_conveyor")

        # Colour-based description
        colour_use = describe_power_up_use("dragon_roar", selected_colour="cyan")
        self.assertTrue(colour_use["eligible"])
        self.assertEqual(colour_use["selected_colour"], "cyan")
        self.assertFalse(colour_use["game_action_performed"])

        # Extra tray requires observed slots
        tray = describe_power_up_use("extra_tray", extra_slots=3)
        self.assertTrue(tray["eligible"])
        self.assertEqual(tray["slots_added"], 3)
        self.assertFalse(tray["game_action_performed"])

        # Source inventory not mutated by planning
        self.assertEqual(self.inventory.gold, self.original_inventory.gold)
        self.assertEqual(self.inventory.prices, self.original_inventory.prices)
        self.assertEqual(self.inventory.charges, self.original_inventory.charges)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)
        # No gameplay verification claimed anywhere in the results
        self.assertFalse(plan.get("gameplay_verified", False))
        self.assertFalse(use.get("gameplay_verified", False))
        self.assertFalse(colour_use.get("gameplay_verified", False))

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any evaluation."""
        with self.assertRaises(TypeError):
            describe_power_up_use(123)  # non-string name

        with self.assertRaises(TypeError):
            describe_power_up_use(None)

        # Unknown name is advisory rejection, not exception
        unknown = describe_power_up_use("not_a_power_up")
        self.assertFalse(unknown["eligible"])
        self.assertEqual(unknown["reason"], "UNKNOWN_POWER_UP")

        # Invalid inventory states
        bad = PowerUpInventory(gold=-1)
        self.assertTrue(bad.validate())

        bad_price = PowerUpInventory(gold=10, prices={"magic_glove": -5})
        self.assertTrue(bad_price.validate())

        with self.assertRaises(TypeError):
            PowerUpInventory(gold=5).record_level_gold_reward("10")

        with self.assertRaises(ValueError):
            PowerUpInventory(gold=5).record_level_gold_reward(-1)

        with self.assertRaises(ValueError):
            PowerUpInventory().record_level_gold_reward(10)  # gold unobserved

    def test_powerup_edge_regressions(self):
        """Additional synthetic edge regressions for power-up inventory and
        description.

        Covers can_afford unobserved/unknown, purchase_plan insufficient/invalid
        states, describe_power_up_use missing required observations (None/zero/
        negative/bool slots, missing board circle, missing colour), bool gold
        rejection, whitespace/unknown names, and that planning never mutates
        inventory or claims purchases/actions. Chains to occupancy_mask on pure
        in-memory synthetic data. Offline/advisory only.
        """
        # can_afford returns None when gold, price, or name is unobserved/unknown
        empty = PowerUpInventory()
        self.assertIsNone(empty.can_afford("magic_glove"))
        self.assertIsNone(empty.can_afford("unknown"))
        observed_no_price = PowerUpInventory(gold=50)
        self.assertIsNone(observed_no_price.can_afford("magic_glove"))

        # purchase_plan advisory rejections
        unknown_plan = self.inventory.purchase_plan("not_real")
        self.assertFalse(unknown_plan["eligible"])
        self.assertEqual(unknown_plan["reason"], "UNKNOWN_POWER_UP")

        poor = PowerUpInventory(gold=10, prices={"dragon_roar": 40})
        poor_plan = poor.purchase_plan("dragon_roar")
        self.assertFalse(poor_plan["eligible"])
        self.assertEqual(poor_plan["reason"], "INSUFFICIENT_GOLD")
        self.assertFalse(poor_plan["purchase_performed"])

        invalid = PowerUpInventory(gold=-1, prices={"magic_glove": 10})
        invalid_plan = invalid.purchase_plan("magic_glove")
        self.assertFalse(invalid_plan["eligible"])
        self.assertEqual(invalid_plan["reason"], "INVALID_RESOURCE_STATE")

        # describe edges: extra_tray requires positive int slots
        for bad_slots in (None, 0, -1, True, 1.5, "2"):
            result = describe_power_up_use("extra_tray", extra_slots=bad_slots)
            self.assertIsNone(result["eligible"])
            self.assertEqual(result["reason"], "SLOT_INCREMENT_UNOBSERVED")

        # magic_glove requires a board circle
        no_circle = describe_power_up_use("magic_glove")
        self.assertIsNone(no_circle["eligible"])
        self.assertEqual(no_circle["reason"], "BOARD_CIRCLE_NOT_SELECTED")

        # colour power-ups require observed colour
        no_colour = describe_power_up_use("angel_slime")
        self.assertIsNone(no_colour["eligible"])
        self.assertEqual(no_colour["reason"], "TARGET_COLOUR_UNOBSERVED")
        no_colour2 = describe_power_up_use("dragon_roar", selected_colour=None)
        self.assertIsNone(no_colour2["eligible"])

        # whitespace / empty name is unknown (not exception)
        for bad_name in ("", "   ", "\n", "EXTRA_TRAY"):
            result = describe_power_up_use(bad_name)
            self.assertFalse(result["eligible"])
            self.assertEqual(result["reason"], "UNKNOWN_POWER_UP")

        # bool gold is invalid; record rejects bool amount
        bool_gold = PowerUpInventory(gold=True)
        self.assertTrue(bool_gold.validate())
        with self.assertRaises(TypeError):
            PowerUpInventory(gold=5).record_level_gold_reward(True)

        # Planning and description do not mutate inventory
        before = copy.deepcopy(self.inventory)
        self.inventory.purchase_plan("magic_glove")
        describe_power_up_use("dragon_roar", selected_colour="red")
        self.assertEqual(self.inventory.gold, before.gold)
        self.assertEqual(self.inventory.prices, before.prices)
        self.assertEqual(self.inventory.charges, before.charges)

        # Chain to occupancy_mask; provisional and taps still disabled
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains false; no purchase/action claimed
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(unknown_plan.get("purchase_performed", False))
        self.assertFalse(poor_plan.get("purchase_performed", False))


if __name__ == "__main__":
    unittest.main()
