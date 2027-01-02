#!/usr/bin/env python3
"""Additional edge-case regressions for powerups.PowerUpInventory and describe_power_up_use.

Fail-closed TypeError on non-string selected_colour; empty/whitespace selected_colour treated as unobserved.
Additional malformed inventory key/value edges, whitespace names, bool/float gold edges.
Pure synthetic valid path leaves inventory unmutated, purchase_performed=False, game_action_performed=False.
GAME_TAPS_ENABLED remains False. Offline/advisory only. No private fixtures. No gameplay taps.
"""

import unittest

from powerups import PowerUpInventory, describe_power_up_use
import main


class AdditionalPowerUpsEdgeCases(unittest.TestCase):
    def test_describe_rejects_non_string_selected_colour(self):
        for bad in (1, 1.5, True, False, [], {}, object()):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    describe_power_up_use("angel_slime", selected_colour=bad)
                with self.assertRaises(TypeError):
                    describe_power_up_use("dragon_roar", selected_colour=bad)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_describe_treats_empty_or_whitespace_colour_as_unobserved(self):
        for empty in ("", " ", "\t", "\n", "   "):
            with self.subTest(empty=empty):
                result = describe_power_up_use("angel_slime", selected_colour=empty)
                self.assertIsNone(result["eligible"])
                self.assertEqual(result["reason"], "TARGET_COLOUR_UNOBSERVED")
                self.assertFalse(result.get("game_action_performed", False))
                result2 = describe_power_up_use("dragon_roar", selected_colour=empty)
                self.assertIsNone(result2["eligible"])
                self.assertEqual(result2["reason"], "TARGET_COLOUR_UNOBSERVED")
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_whitespace_and_empty_names_are_unknown(self):
        for name in ("", " ", "\t", "unknown", "extra"):
            with self.subTest(name=name):
                self.assertIsNone(PowerUpInventory(gold=10, prices={"extra_tray": 5}).can_afford(name))
                plan = PowerUpInventory(gold=10, prices={"extra_tray": 5}).purchase_plan(name)
                self.assertFalse(plan["eligible"])
                self.assertEqual(plan["reason"], "UNKNOWN_POWER_UP")
                desc = describe_power_up_use(name)
                self.assertFalse(desc["eligible"])
                self.assertEqual(desc["reason"], "UNKNOWN_POWER_UP")
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_inventory_validate_rejects_non_str_keys_and_bad_values(self):
        self.assertTrue(PowerUpInventory(prices={1: 10}).validate())
        self.assertTrue(PowerUpInventory(prices={"extra_tray": 1.5}).validate())
        self.assertTrue(PowerUpInventory(charges={True: 1}).validate())
        self.assertTrue(PowerUpInventory(charges={"angel_slime": -1}).validate())
        self.assertTrue(PowerUpInventory(gold=True).validate())
        self.assertTrue(PowerUpInventory(gold=1.0).validate())
        self.assertTrue(PowerUpInventory(extra_tray_slots=1.5).validate())
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_valid_paths_unmutated_and_no_action_or_verification_claims(self):
        inv = PowerUpInventory(gold=100, prices={"extra_tray": 40, "angel_slime": 20}, charges={"extra_tray": 1})
        original_gold = inv.gold
        plan = inv.purchase_plan("extra_tray")
        self.assertTrue(plan["eligible"])
        self.assertFalse(plan["purchase_performed"])
        self.assertEqual(inv.gold, original_gold)
        self.assertFalse(plan["gameplay_verified"])
        self.assertFalse(plan["live_execution_allowed"])
        self.assertFalse(plan["game_taps_enabled"])

        desc = describe_power_up_use("angel_slime", selected_colour="red")
        self.assertTrue(desc["eligible"])
        self.assertFalse(desc["game_action_performed"])
        self.assertFalse(desc["gameplay_verified"])
        self.assertFalse(desc["live_execution_allowed"])
        self.assertFalse(desc["game_taps_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Reward path
        inv2 = PowerUpInventory(gold=10)
        self.assertEqual(inv2.record_level_gold_reward(5), 15)
        self.assertEqual(inv2.gold, 15)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
