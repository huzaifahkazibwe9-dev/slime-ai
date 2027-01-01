import unittest
import math
from game_state import LifeState, LIFE_INTERVAL


class LifeStateReportsTests(unittest.TestCase):
    def setUp(self):
        self.fresh = LifeState(lives=3, last_regeneration=1000.0, maximum=5)
        self.at_max = LifeState(lives=5, last_regeneration=1000.0, maximum=5)
        self.no_max = LifeState(lives=2, last_regeneration=1000.0)

    def test_available_report_below_max(self):
        report = self.fresh.available_report()
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], 3)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_available_report_at_max(self):
        report = self.at_max.available_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 5)

    def test_available_report_no_max(self):
        report = self.no_max.available_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 2)

    def test_seconds_until_next_report_normal(self):
        # 100 seconds after last_regeneration → 1700 left in interval
        report = self.fresh.seconds_until_next_report(now=1100.0)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], LIFE_INTERVAL - 100)

    def test_seconds_until_next_report_at_max(self):
        report = self.at_max.seconds_until_next_report(now=2000.0)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)

    def test_seconds_until_next_report_non_finite(self):
        report = self.fresh.seconds_until_next_report(now=float("nan"))
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)
        # state unchanged
        self.assertEqual(self.fresh.lives, 3)

    def test_seconds_until_next_report_non_finite_last(self):
        bad = LifeState(lives=1, last_regeneration=float("inf"))
        report = bad.seconds_until_next_report(now=1000.0)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)

    def test_update_report_no_gain(self):
        before_lives = self.fresh.lives
        before_last = self.fresh.last_regeneration
        report = self.fresh.update_report(now=1100.0)  # only 100s, no full interval
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 3)
        self.assertEqual(self.fresh.lives, before_lives)
        self.assertEqual(self.fresh.last_regeneration, before_last)

    def test_update_report_gain(self):
        report = self.fresh.update_report(now=1000.0 + LIFE_INTERVAL + 10)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 4)
        self.assertEqual(self.fresh.lives, 4)
        self.assertAlmostEqual(self.fresh.last_regeneration, 1000.0 + LIFE_INTERVAL)

    def test_update_report_respects_maximum(self):
        near = LifeState(lives=4, last_regeneration=1000.0, maximum=5)
        report = near.update_report(now=1000.0 + 2 * LIFE_INTERVAL)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 5)
        self.assertEqual(near.lives, 5)

    def test_update_report_non_finite_noop(self):
        before = self.fresh.lives
        report = self.fresh.update_report(now=float("nan"))
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], before)
        self.assertEqual(self.fresh.lives, before)

    def test_update_report_safety_flags(self):
        report = self.fresh.update_report(now=1000.0)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_contract_preservation(self):
        # Underlying methods still behave as before
        self.assertEqual(self.fresh.available(), self.fresh.available_report()["result"])
        self.assertEqual(
            self.fresh.seconds_until_next(1100.0),
            self.fresh.seconds_until_next_report(1100.0)["result"],
        )


if __name__ == "__main__":
    unittest.main()
