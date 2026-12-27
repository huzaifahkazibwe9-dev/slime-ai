#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for geometry_validation.

Uses only in-memory synthetic data. Does not enable gameplay taps, purchases,
or depend on private Level 39 fixtures.
"""

import copy
import unittest

from geometry_validation import validate_calibration
from occupancy_mask import build_occupancy_mask
import main


def _minimal_valid_calibration():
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


class GeometryValidationAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.calibration = _minimal_valid_calibration()
        self.original = copy.deepcopy(self.calibration)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_geometry_validation_advisory_chain(self):
        """Extend synthetic offline pipeline with geometry_validation.validate_calibration
        chained to occupancy_mask on pure in-memory synthetic data. Confirms
        advisory report with actual_firing_verified and gameplay_access_enabled
        remaining False, inputs not mutated, occupancy provisional, and
        fail-closed TypeError/ValueError on invalid inputs. No private fixtures.
        Offline/advisory only.
        """
        report = validate_calibration(self.calibration)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["all_coordinate_checks_passed"])
        self.assertFalse(report["actual_firing_verified"])
        self.assertFalse(report["gameplay_access_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(report["shooters_checked"], 8)
        self.assertEqual(len(report["results"]), 8)
        for item in report["results"]:
            self.assertFalse(item["actual_firing_verified"])
            self.assertFalse(item["gameplay_access_enabled"])
            self.assertTrue(item["screen_position_verified"])

        # Inputs not mutated
        self.assertEqual(self.calibration, self.original)

        # Chain to occupancy_mask on synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("gameplay_verified", False))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any evaluation."""
        with self.assertRaises(TypeError):
            validate_calibration(None)
        with self.assertRaises(TypeError):
            validate_calibration([])
        with self.assertRaises(TypeError):
            validate_calibration("not-a-dict")

        unconfirmed = _minimal_valid_calibration()
        unconfirmed["verified_by_user"] = False
        with self.assertRaises(ValueError) as ctx:
            validate_calibration(unconfirmed)
        self.assertIn("not user-confirmed", str(ctx.exception))

        bad_size = _minimal_valid_calibration()
        bad_size["image_size"] = [1080]
        with self.assertRaises(TypeError):
            validate_calibration(bad_size)

        bad_bool = _minimal_valid_calibration()
        bad_bool["image_size"] = [True, 2220]
        with self.assertRaises(TypeError):
            validate_calibration(bad_bool)

        negative = _minimal_valid_calibration()
        negative["board_grid"] = [35, -1]
        with self.assertRaises(ValueError):
            validate_calibration(negative)

        no_shooters = _minimal_valid_calibration()
        no_shooters["shooters"] = "not-a-list"
        with self.assertRaises(TypeError):
            validate_calibration(no_shooters)

        empty_id = _minimal_valid_calibration()
        empty_id["shooters"][0]["id"] = ""
        with self.assertRaises(TypeError):
            validate_calibration(empty_id)


if __name__ == "__main__":
    unittest.main()
