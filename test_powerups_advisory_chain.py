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


if __name__ == "__main__":
    unittest.main()
