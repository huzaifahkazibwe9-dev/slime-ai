#!/usr/bin/env python3
"""Unit tests for observation_region_audit.audit_observation_report.

Non-breaking advisory wrapper. Confirms safety flags are always present,
TypeError/ValueError are fail-closed into ok=False, valid synthetic inputs
succeed, and inputs are not mutated. Offline/advisory only. No private
fixtures. No gameplay taps.
"""

import copy
import unittest

from observation_region_audit import audit_observation_report
import main


def _valid_observation():
    return {
        "image_size": [300, 200],
        "grid_size": [3, 2],
        "bounds": [10, 10, 290, 190],
        "board": [
            ["cyan", "cyan", "white"],
            ["cyan", "white", "white"],
        ],
        "raw_rgb": [
            [[10, 180, 230], [10, 180, 230], [245, 245, 245]],
            [[10, 180, 230], [245, 245, 245], [245, 245, 245]],
        ],
        "counts": {"cyan": 3, "white": 3},
        "source_sha256": "c" * 64,
        "snapshot_id": "sha256:" + "c" * 64,
        "board_snapshot_id": "sha256:" + "c" * 64,
        "gameplay_verified": False,
        "vision_classification_verified": False,
        "game_taps_enabled": False,
    }


class ObservationRegionAuditReportTests(unittest.TestCase):
    def setUp(self):
        self.data = _valid_observation()

    def test_valid_succeeds_with_flags(self):
        original = copy.deepcopy(self.data)
        report = audit_observation_report(self.data)
        self.assertTrue(report["ok"])
        self.assertIsNotNone(report["result"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["total_cells"], 6)
        self.assertEqual(report["result"]["region_count"], 2)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertEqual(self.data, original)

    def test_typeerror_fail_closed(self):
        for invalid in (None, [], "string", 42, True):
            with self.subTest(invalid=invalid):
                report = audit_observation_report(invalid)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsNotNone(report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_valueerror_fail_closed(self):
        bad = copy.deepcopy(self.data)
        bad["counts"]["cyan"] = 99
        report = audit_observation_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("colour counts", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_mutation_on_success(self):
        original = copy.deepcopy(self.data)
        audit_observation_report(self.data)
        self.assertEqual(self.data, original)

    def test_no_mutation_on_failure(self):
        original = copy.deepcopy(self.data)
        bad = copy.deepcopy(self.data)
        bad["counts"]["cyan"] = 99
        audit_observation_report(bad)
        self.assertEqual(bad["counts"]["cyan"], 99)
        self.assertEqual(self.data, original)


if __name__ == "__main__":
    unittest.main()
