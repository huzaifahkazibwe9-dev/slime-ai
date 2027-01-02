#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for color_matcher.build_color_match_report.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from color_matcher import build_color_match_report, rgb_distance
from occupancy_mask import build_occupancy_mask
import main


class ColorMatcherAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board_data = {
            "raw_rgb": [
                [[255, 0, 0], [0, 255, 0]],
                [[0, 0, 255], [255, 255, 0]],
            ]
        }
        self.shooter_data = {
            "visible_shooters": [
                {
                    "id": "s1",
                    "color": {"name": "red", "rgb": [250, 10, 10]},
                    "ammo": 3,
                }
            ]
        }
        self.original_board = copy.deepcopy(self.board_data)
        self.original_shooter = copy.deepcopy(self.shooter_data)
        # Independent board for occupancy
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_color_matcher_advisory_chain(self):
        """Extend synthetic offline pipeline with color_matcher.build_color_match_report
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (confirmed_targets, gameplay_colour_mapping_verified
        and game_taps_enabled remain False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        report = build_color_match_report(self.board_data, self.shooter_data)
        self.assertIsInstance(report, dict)
        self.assertIn("results", report)
        self.assertEqual(len(report["results"]), 1)
        self.assertFalse(report["confirmed_targets"])
        self.assertFalse(report["gameplay_colour_mapping_verified"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("warning", report)
        self.assertGreaterEqual(report["results"][0]["matching_cells"], 0)

        # Inputs are never mutated
        self.assertEqual(self.board_data, self.original_board)
        self.assertEqual(self.shooter_data, self.original_shooter)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report("not a dict", self.shooter_data)
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report(self.board_data, "not a dict")
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report({"raw_rgb": []}, self.shooter_data)
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report({"raw_rgb": [["not rgb"]]}, self.shooter_data)
        with self.assertRaises((TypeError, ValueError)):
            rgb_distance([1, 2], [3, 4, 5])  # wrong length
        with self.assertRaises((TypeError, ValueError)):
            rgb_distance([1, 2, float("nan")], [3, 4, 5])

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(build_color_match_report, "game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
