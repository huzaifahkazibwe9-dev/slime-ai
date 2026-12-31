"""Additional synthetic edge-case regressions for ammo_reconciliation report wrappers.

These tests cover more TypeError/ValueError paths and confirm safety flags.
They use only synthetic data, perform no filesystem I/O against private fixtures,
and never enable gameplay taps or claim verification.
"""

import unittest

from ammo_reconciliation import (
    validate_ammo_observation_report,
    reconcile_simulated_ammo_report,
)


class AmmoReconciliationExtraEdgeTests(unittest.TestCase):
    def test_validate_report_rejects_empty_position_id(self):
        report = validate_ammo_observation_report("", 5, {})
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty string", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_validate_report_rejects_non_dict_observations(self):
        report = validate_ammo_observation_report("pos1", 5, "not-a-dict")
        self.assertFalse(report["ok"])
        self.assertIn("must be a dict", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_validate_report_rejects_boolean_ammo_via_underlying(self):
        # Underlying validation treats bool as invalid count; report surfaces the outcome
        observations = {
            "position_id": "pos1",
            "capture_session_id": "sess",
            "board_snapshot_id": "sha256:" + "a" * 64,
            "observed_at": "2026-12-31T00:00:00+00:00",
            "ammo_verified_by_user": True,
        }
        report = validate_ammo_observation_report("pos1", True, observations)
        self.assertTrue(report["ok"])  # does not raise; returns unverified result
        self.assertFalse(report["result"]["verified"])
        self.assertFalse(report["game_taps_enabled"])

    def test_reconcile_report_rejects_negative_via_type_check(self):
        report = reconcile_simulated_ammo_report(-1, 0, 0)
        self.assertTrue(report["ok"])  # no raise; returns inconsistent
        self.assertFalse(report["result"]["consistent"])
        self.assertEqual(report["result"]["status"], "INVALID_AMMUNITION_COUNTS")
        self.assertFalse(report["gameplay_verified"])

    def test_reconcile_report_flags_on_mismatch(self):
        report = reconcile_simulated_ammo_report(10, 3, 5)
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"]["consistent"])
        self.assertEqual(report["result"]["status"], "AMMUNITION_DELTA_MISMATCH")
        self.assertFalse(report["live_execution_allowed"])

    def test_both_reports_always_expose_safety_flags(self):
        v = validate_ammo_observation_report("x", 1, {})
        r = reconcile_simulated_ammo_report(1, 0, 1)
        for report in (v, r):
            self.assertIn("ok", report)
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
