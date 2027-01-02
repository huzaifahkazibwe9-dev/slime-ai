#!/usr/bin/env python3
"""Unit tests for ammo_reconciliation report wrappers.

Non-breaking advisory report wrappers. Confirms safety flags, fail-closed
on TypeError/ValueError, and no mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from ammo_reconciliation import (
    validate_ammo_observation_report,
    reconcile_simulated_ammo_report,
)


class AmmoReconciliationReportTests(unittest.TestCase):
    def setUp(self):
        self.valid_observations = {
            "position_id": "pos1",
            "capture_session_id": "sess1",
            "board_snapshot_id": "snap1",
            "observed_at": "2026-01-01T00:00:00Z",
            "ammo_verified_by_user": True,
        }

    def test_valid_ammo_observation_report(self):
        obs = copy.deepcopy(self.valid_observations)
        report = validate_ammo_observation_report("pos1", 5, obs)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertTrue(report["result"]["verified"])
        self.assertEqual(report["result"]["ammo"], 5)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation
        self.assertEqual(obs, self.valid_observations)

    def test_type_error_ammo_observation_report(self):
        report = validate_ammo_observation_report(123, 5, self.valid_observations)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("position_id", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_reconcile_report(self):
        report = reconcile_simulated_ammo_report(10, 3, 7)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"]["consistent"])
        self.assertEqual(report["result"]["status"], "RECONCILED")
        self.assertEqual(report["result"]["expected_remaining"], 7)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_invalid_counts_reconcile_report(self):
        report = reconcile_simulated_ammo_report(-1, 3, 7)
        self.assertTrue(report["ok"])  # does not raise
        self.assertIsNone(report["error"])
        self.assertFalse(report["result"]["consistent"])
        self.assertEqual(report["result"]["status"], "INVALID_AMMUNITION_COUNTS")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_reconcile_report(self):
        report = reconcile_simulated_ammo_report("bad", 3, 7)
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"]["consistent"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
