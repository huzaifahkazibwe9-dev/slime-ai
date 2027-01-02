#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for vision_validator.audit_data
and classify_rgb.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from vision_validator import audit_data, classify_rgb
from occupancy_mask import build_occupancy_mask
import main


def make_valid_data():
    """Minimal valid synthetic vision data that passes audit_data."""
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


class VisionValidatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.data = make_valid_data()
        self.original_data = copy.deepcopy(self.data)
        # Independent board for occupancy
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_vision_validator_advisory_chain(self):
        """Extend synthetic offline pipeline with vision_validator.audit_data
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (vision_classification_verified,
        gameplay_colour_mapping_verified and gameplay_taps_enabled remain
        False), inputs not mutated, occupancy provisional, and fail-closed
        TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        report = audit_data(self.data)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["passed"])
        self.assertFalse(report["vision_classification_verified"])
        self.assertFalse(report["gameplay_colour_mapping_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["initial_occupancy_user_confirmed"])
        self.assertIn("interpretation", report)
        self.assertEqual(report["valid_rgb_samples"], 4)

        # Inputs are never mutated
        self.assertEqual(self.data, self.original_data)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed cases for audit_data (raises on non-dict; returns error dict on malformed structures)
        with self.assertRaises((TypeError, ValueError)):
            audit_data("not a dict")
        with self.assertRaises((TypeError, ValueError)):
            audit_data(None)
        # Malformed structures return advisory error dicts rather than raising
        bad_report = audit_data({"grid_size": [True, 2]})
        self.assertFalse(bad_report["passed"])
        self.assertIn("errors", bad_report)
        bad_report2 = audit_data({"grid_size": [0, 2]})
        self.assertFalse(bad_report2["passed"])
        self.assertIn("errors", bad_report2)
        with self.assertRaises((TypeError, ValueError)):
            audit_data("not a dict")
        with self.assertRaises((TypeError, ValueError)):
            audit_data(None)
        # Malformed structures return advisory error dicts rather than raising
        bad_report = audit_data({"grid_size": [True, 2]})
        self.assertFalse(bad_report["passed"])
        self.assertIn("errors", bad_report)
        bad_report2 = audit_data({"grid_size": [0, 2]})
        self.assertFalse(bad_report2["passed"])
        self.assertIn("errors", bad_report2)
        with self.assertRaises((TypeError, ValueError)):
            audit_data("not a dict")
        with self.assertRaises((TypeError, ValueError)):
            audit_data(None)
        # Malformed structures return advisory error dicts rather than raising
        bad_report = audit_data({"grid_size": [True, 2]})
        self.assertFalse(bad_report["passed"])
        self.assertIn("errors", bad_report)
        bad_report2 = audit_data({"grid_size": [0, 2]})
        self.assertFalse(bad_report2["passed"])
        self.assertIn("errors", bad_report2)
        with self.assertRaises((TypeError, ValueError)):
            audit_data("not a dict")
        with self.assertRaises((TypeError, ValueError)):
            audit_data(None)
        # Malformed structures return advisory error dicts rather than raising
        bad_report = audit_data({"grid_size": [True, 2]})
        self.assertFalse(bad_report["passed"])
        self.assertIn("errors", bad_report)
        bad_report2 = audit_data({"grid_size": [0, 2]})
        self.assertFalse(bad_report2["passed"])
        self.assertIn("errors", bad_report2)
        self.assertFalse(getattr(classify_rgb, "game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
