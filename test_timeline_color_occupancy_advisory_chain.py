#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining conveyor_timeline,
color_matcher and occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from conveyor_timeline import build_timeline_report
from color_matcher import build_color_match_report
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_observations():
    """Minimal valid observations dict for the four sides (white + blue/cyan)."""
    return {
        "bottom_1": {"ammo": 5, "position_id": "bottom_1"},
        "right_2": {"ammo": 4, "position_id": "right_2"},
        "top_2": {"ammo": 3, "position_id": "top_2"},
        "left_1": {"ammo": 2, "position_id": "left_1"},
        "bottom_2": {"ammo": 6, "position_id": "bottom_2"},
        "right_1": {"ammo": 5, "position_id": "right_1"},
        "top_1": {"ammo": 4, "position_id": "top_1"},
        "left_2": {"ammo": 3, "position_id": "left_2"},
    }


def _make_synthetic_board_and_shooters():
    board_data = {
        "raw_rgb": [
            [[255, 255, 255], [100, 200, 250]],
            [[200, 50, 200], [180, 100, 50]],
        ]
    }
    shooter_data = {
        "visible_shooters": [
            {
                "id": "top_1",
                "color": {"name": "white", "rgb": [250, 250, 250]},
                "ammo": 5,
            },
            {
                "id": "top_2",
                "color": {"name": "cyan", "rgb": [90, 190, 240]},
                "ammo": 4,
            },
        ]
    }
    return board_data, shooter_data


class TimelineColorOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observations = _make_synthetic_observations()
        self.original_obs = copy.deepcopy(self.observations)
        self.board_data, self.shooter_data = _make_synthetic_board_and_shooters()
        self.original_board = copy.deepcopy(self.board_data)
        self.original_shooters = copy.deepcopy(self.shooter_data)
        self.occupancy_board = [
            ["white", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_timeline_color_occupancy_advisory_chain(self):
        """Chain conveyor_timeline.build_timeline_report to color_matcher.build_color_match_report
        to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data.

        Confirms advisory/structural outputs only (no gameplay flags claimed as true),
        inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False.
        """
        # 1. Timeline report (advisory)
        report = build_timeline_report(self.observations)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("identity_verified", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertFalse(report.get("timestamps_known", True))
        # Inputs not mutated
        self.assertEqual(self.observations, self.original_obs)

        # 2. Colour match report (advisory)
        match_report = build_color_match_report(self.board_data, self.shooter_data)
        self.assertIsInstance(match_report, dict)
        self.assertFalse(match_report.get("confirmed_targets", True))
        self.assertFalse(match_report.get("game_taps_enabled", True))
        self.assertFalse(match_report.get("gameplay_colour_mapping_verified", True))
        # Inputs not mutated
        self.assertEqual(self.board_data, self.original_board)
        self.assertEqual(self.shooter_data, self.original_shooters)

        # 3. Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            build_timeline_report("not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            build_timeline_report({})  # missing required positions

        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report("not-a-dict", self.shooter_data)
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report(self.board_data, "not-a-dict")

        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["cyan", True]])  # invalid cell


if __name__ == "__main__":
    unittest.main()
