#!/usr/bin/env python3
"""Unit tests for vision_validator.audit_data_report.

Non-breaking advisory wrapper. Surfaces TypeError/ValueError as ok=False.
Synthetic offline fixtures only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import unittest

from vision_validator import audit_data, audit_data_report


def _minimal_valid_data():
    """Return a minimal 2x2 synthetic observation that passes audit_data."""
    return {
        "grid_size": [2, 2],
        "board": [
            ["white", "red"],
            ["cyan", "orange"]
        ],
        "raw_rgb": [
            [[255, 255, 255], [255, 0, 0]],
            [[0, 255, 255], [255, 128, 0]]
        ],
        "counts": {
            "white": 1, "red": 1, "cyan": 1, "orange": 1
        },
        "occupancy": {
            "initial_occupancy_user_confirmed": False
        }
    }


class TestAuditDataReport(unittest.TestCase):
    def test_valid_synthetic_success(self):
        data = _minimal_valid_data()
        report = audit_data_report(data)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertTrue(report["result"]["passed"])
        self.assertEqual(report["result"]["valid_rgb_samples"], 4)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying also carries the flags
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])

    def test_non_dict_type_error(self):
        for bad in (None, [], "string", 42, 3.14, True):
            with self.subTest(bad=bad):
                report = audit_data_report(bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIn("data must be a dict", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_invalid_grid_size_still_ok_true_with_passed_false(self):
        # audit_data returns a failed report dict rather than raising for bad grid_size
        data = _minimal_valid_data()
        data["grid_size"] = [0, 2]
        report = audit_data_report(data)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["result"]["passed"])
        self.assertIn("Invalid grid_size", report["result"]["errors"])
        self.assertFalse(report["gameplay_verified"])

    def test_label_mismatch_ok_true_passed_false(self):
        data = _minimal_valid_data()
        data["board"][0][0] = "red"
        report = audit_data_report(data)
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"]["passed"])
        self.assertGreater(report["result"]["classification_mismatch_count"], 0)
        self.assertFalse(report["game_taps_enabled"])

    def test_underlying_contract_unchanged(self):
        data = _minimal_valid_data()
        direct = audit_data(data)
        report = audit_data_report(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_flags_present_on_error(self):
        report = audit_data_report(None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        data = _minimal_valid_data()
        original_board = [row[:] for row in data["board"]]
        report = audit_data_report(data)
        self.assertTrue(report["ok"])
        self.assertEqual(data["board"], original_board)


if __name__ == "__main__":
    unittest.main(verbosity=2)
