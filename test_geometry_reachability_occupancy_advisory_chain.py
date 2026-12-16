#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for geometry + reachability + occupancy.

Chains geometry_validation.validate_calibration to reachability_auditor.trace_lane
and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data.
Confirms advisory/structural outputs only (actual_firing_verified and
gameplay_access_enabled remain False, lane report has no gameplay flags,
occupancy provisional verified=False), inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed TypeError/ValueError on malformed inputs.

Offline/advisory only. No private fixtures. No gameplay taps.
"""

import copy
import unittest

from geometry_validation import validate_calibration
from reachability_auditor import trace_lane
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


class GeometryReachabilityOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.calibration = _minimal_valid_calibration()
        self.original_calibration = copy.deepcopy(self.calibration)

        # Independent synthetic board for reachability (small, rectangular)
        self.reach_board = [
            ["red", None, "red"],
            [None, "red", None],
            ["red", None, "red"],
        ]
        self.original_reach = copy.deepcopy(self.reach_board)
        self.first_cell = (0, 0)
        self.direction = "right"
        self.target_colour = "red"

        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_geometry_reachability_occupancy_chain(self):
        """Chain geometry validation to reachability lane trace and occupancy.

        Confirms:
        - geometry report is advisory (actual_firing_verified=False,
          gameplay_access_enabled=False)
        - reachability lane report is structural/advisory (no gameplay flags)
        - occupancy provisional (verified=False)
        - inputs not mutated
        - main.GAME_TAPS_ENABLED remains False
        """
        # Geometry validation (advisory only)
        geo_report = validate_calibration(self.calibration)
        self.assertIsInstance(geo_report, dict)
        self.assertTrue(geo_report["all_coordinate_checks_passed"])
        self.assertFalse(geo_report["actual_firing_verified"])
        self.assertFalse(geo_report["gameplay_access_enabled"])
        self.assertEqual(geo_report["shooters_checked"], 8)
        for item in geo_report["results"]:
            self.assertFalse(item["actual_firing_verified"])
            self.assertFalse(item["gameplay_access_enabled"])

        # Calibration input not mutated
        self.assertEqual(self.calibration, self.original_calibration)

        # Reachability lane trace (advisory/structural)
        lane_result = trace_lane(
            self.reach_board, self.first_cell, self.direction, self.target_colour
        )
        self.assertIsInstance(lane_result, dict)
        self.assertIn(
            lane_result["status"],
            (
                "EXPOSED_MATCHING_RUN",
                "NO_MATCHING_TILES",
                "BLOCKED_BY_DIFFERENT_COLOUR",
                "MATCHING_RUN_THEN_BLOCKED",
            ),
        )
        self.assertEqual(lane_result["target_colour"], self.target_colour)
        self.assertNotIn("gameplay_verified", lane_result)
        self.assertNotIn("game_taps_enabled", lane_result)
        self.assertFalse(lane_result.get("gameplay_verified", False))
        self.assertFalse(lane_result.get("game_taps_enabled", False))

        # Reachability board not mutated
        self.assertEqual(self.reach_board, self.original_reach)

        # Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs for each stage."""
        # Geometry
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration([])
        unconfirmed = _minimal_valid_calibration()
        unconfirmed["verified_by_user"] = False
        with self.assertRaises(ValueError):
            validate_calibration(unconfirmed)

        # Reachability
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(None, self.first_cell, self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.reach_board, "not-a-cell", self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.reach_board, self.first_cell, "diagonal", self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.reach_board, self.first_cell, self.direction, "")

        # Occupancy
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["cyan"], ["red", "blue"]])  # non-rectangular


if __name__ == "__main__":
    unittest.main()
