#!/usr/bin/env python3
"""Unit tests for geometry_validation.validate_calibration_report.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, structural results on synthetic calibration, and no
mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from geometry_validation import validate_calibration_report


def _base_calibration():
    """Minimal synthetic calibration that passes all checks against EXPECTED."""
    return {
        "verified_by_user": True,
        "image_size": [1080, 2220],
        "board_grid": [35, 35],
        "directions": {
            "bottom": "up",
            "right": "left",
            "top": "down",
            "left": "right",
        },
        "shooters": [
            {"id": "bottom_1", "segment": "bottom", "center": [400, 1500]},
            {"id": "bottom_2", "segment": "bottom", "center": [535, 1500]},
            {"id": "right_1", "segment": "right", "center": [1000, 665]},
            {"id": "right_2", "segment": "right", "center": [1000, 805]},
            {"id": "top_1", "segment": "top", "center": [730, 300]},
            {"id": "top_2", "segment": "top", "center": [845, 300]},
            {"id": "left_1", "segment": "left", "center": [100, 470]},
            {"id": "left_2", "segment": "left", "center": [100, 610]},
        ],
    }


class GeometryValidationReportTests(unittest.TestCase):
    def test_valid_validate_calibration_report(self):
        data = _base_calibration()
        original = copy.deepcopy(data)
        report = validate_calibration_report(data)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["shooters_checked"], 8)
        self.assertTrue(report["result"]["all_coordinate_checks_passed"])
        self.assertFalse(report["result"]["actual_firing_verified"])
        self.assertFalse(report["result"]["gameplay_access_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation of original
        self.assertEqual(data, original)

    def test_type_error_non_dict(self):
        report = validate_calibration_report("not a dict")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("dict", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_unconfirmed(self):
        data = _base_calibration()
        data["verified_by_user"] = False
        report = validate_calibration_report(data)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("user-confirmed", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_malformed_image_size(self):
        data = _base_calibration()
        data["image_size"] = [1080]
        report = validate_calibration_report(data)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("image_size", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_non_positive(self):
        data = _base_calibration()
        data["image_size"] = [0, 2220]
        report = validate_calibration_report(data)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("positive", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_non_list_shooters(self):
        data = _base_calibration()
        data["shooters"] = "not a list"
        report = validate_calibration_report(data)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_shooters_list_fails(self):
        data = _base_calibration()
        data["shooters"] = []
        report = validate_calibration_report(data)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        # Should fail on ID set or similar; flags present
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
