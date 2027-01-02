"""Synthetic offline unit tests for PowerUpInventory advisory report wrappers.

Non-breaking ok/result/error + safety flags (all False). No private fixtures.
No gameplay taps or purchase claims. Offline/advisory only.
"""
import unittest

from powerups import (
    PowerUpInventory,
    validate_report,
    can_afford_report,
    purchase_plan_report,
    record_level_gold_reward_report,
)


class PowerUpInventoryReportTests(unittest.TestCase):
    def _valid_inv(self):
        return PowerUpInventory(
            gold=100,
            prices={"extra_tray": 50, "magic_glove": 80},
            charges={"extra_tray": 0},
            extra_tray_slots=0,
        )

    def test_validate_report_success_empty_errors(self):
        inv = self._valid_inv()
        report = validate_report(inv)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], [])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_validate_report_invalid_gold(self):
        inv = PowerUpInventory(gold=-1)
        report = validate_report(inv)
        self.assertTrue(report["ok"])
        self.assertIsInstance(report["result"], list)
        self.assertTrue(len(report["result"]) >= 1)
        self.assertFalse(report["game_taps_enabled"])

    def test_validate_report_non_inventory(self):
        report = validate_report("not-an-inventory")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("PowerUpInventory", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_can_afford_report_true(self):
        inv = self._valid_inv()
        report = can_afford_report(inv, "extra_tray")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_can_afford_report_false(self):
        inv = PowerUpInventory(gold=10, prices={"extra_tray": 50})
        report = can_afford_report(inv, "extra_tray")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])
        self.assertFalse(report["gameplay_verified"])

    def test_can_afford_report_unknown_or_unobserved(self):
        inv = PowerUpInventory(gold=None)
        report = can_afford_report(inv, "extra_tray")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["result"])

    def test_can_afford_report_type_error_name(self):
        inv = self._valid_inv()
        report = can_afford_report(inv, 42)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_can_afford_report_bad_inventory(self):
        report = can_afford_report(None, "extra_tray")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["live_execution_allowed"])

    def test_purchase_plan_report_affordable(self):
        inv = self._valid_inv()
        report = purchase_plan_report(inv, "extra_tray")
        self.assertTrue(report["ok"])
        self.assertIsNotNone(report["result"])
        self.assertTrue(report["result"]["eligible"])
        self.assertEqual(report["result"]["reason"], "AFFORDABLE")
        self.assertFalse(report["result"]["purchase_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_purchase_plan_report_unknown(self):
        inv = self._valid_inv()
        report = purchase_plan_report(inv, "no_such_up")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"]["eligible"])
        self.assertEqual(report["result"]["reason"], "UNKNOWN_POWER_UP")
        self.assertFalse(report["result"]["purchase_performed"])

    def test_purchase_plan_report_type_error(self):
        inv = self._valid_inv()
        report = purchase_plan_report(inv, None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_record_level_gold_reward_report_success(self):
        inv = self._valid_inv()
        original = inv.gold
        report = record_level_gold_reward_report(inv, 25)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], original + 25)
        self.assertEqual(inv.gold, original + 25)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_record_level_gold_reward_report_negative(self):
        inv = self._valid_inv()
        original = inv.gold
        report = record_level_gold_reward_report(inv, -5)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-negative", report["error"])
        self.assertEqual(inv.gold, original)  # no mutation on failure
        self.assertFalse(report["game_taps_enabled"])

    def test_record_level_gold_reward_report_unobserved_gold(self):
        inv = PowerUpInventory(gold=None)
        report = record_level_gold_reward_report(inv, 10)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("observed", report["error"])
        self.assertIsNone(inv.gold)
        self.assertFalse(report["gameplay_verified"])

    def test_record_level_gold_reward_report_type_error(self):
        inv = self._valid_inv()
        original = inv.gold
        report = record_level_gold_reward_report(inv, 1.5)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertEqual(inv.gold, original)
        self.assertFalse(report["live_execution_allowed"])

    def test_safety_flags_always_false_on_success_and_error(self):
        inv = self._valid_inv()
        for report in (
            validate_report(inv),
            can_afford_report(inv, "extra_tray"),
            purchase_plan_report(inv, "extra_tray"),
            record_level_gold_reward_report(inv, 1),
            validate_report(None),
            can_afford_report(inv, 99),
        ):
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_no_mutation_on_validate_and_can_afford(self):
        inv = self._valid_inv()
        gold_before = inv.gold
        prices_before = dict(inv.prices)
        validate_report(inv)
        can_afford_report(inv, "extra_tray")
        purchase_plan_report(inv, "extra_tray")
        self.assertEqual(inv.gold, gold_before)
        self.assertEqual(inv.prices, prices_before)


if __name__ == "__main__":
    unittest.main()
