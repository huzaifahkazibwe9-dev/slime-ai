#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for conveyor_timeline.build_timeline_report.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from conveyor_timeline import build_timeline_report, ORDER, WHITE_POSITIONS, BLUE_POSITIONS
from occupancy_mask import build_occupancy_mask
import main


def make_valid_observations():
    """Minimal valid observation dict covering all required positions."""
    observations = {}
    for i, side in enumerate(ORDER):
        white_id = WHITE_POSITIONS[i]
        blue_id = BLUE_POSITIONS[i]
        observations[white_id] = {"ammo": 10 - i, "position_id": white_id}
        observations[blue_id] = {"ammo": 20 - i, "position_id": blue_id}
    return observations


class ConveyorTimelineAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observations = make_valid_observations()
        self.original_observations = copy.deepcopy(self.observations)
        # Independent board for occupancy
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_conveyor_timeline_advisory_chain(self):
        """Extend synthetic offline pipeline with conveyor_timeline.build_timeline_report
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (identity_verified, timestamps_known and
        gameplay_taps_enabled remain False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        report = build_timeline_report(self.observations)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["sequence"], ORDER)
        self.assertEqual(len(report["snapshots"]), 4)
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["timestamps_known"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertTrue(report["sequence_confirmed_by_user"])  # as constructed for the synthetic path

        # Inputs are never mutated
        self.assertEqual(self.observations, self.original_observations)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            build_timeline_report("not a dict")
        with self.assertRaises((TypeError, ValueError)):
            build_timeline_report([])
        with self.assertRaises((TypeError, ValueError)):
            bad = make_valid_observations()
            bad[""] = {"ammo": 1}
            build_timeline_report(bad)
        with self.assertRaises((TypeError, ValueError)):
            bad = make_valid_observations()
            bad["bottom_1"] = "not a dict"
            build_timeline_report(bad)
        with self.assertRaises((TypeError, ValueError)):
            bad = make_valid_observations()
            del bad["bottom_1"]
            build_timeline_report(bad)
        with self.assertRaises((TypeError, ValueError)):
            bad = make_valid_observations()
            bad["bottom_1"]["ammo"] = -1
            build_timeline_report(bad)
        with self.assertRaises((TypeError, ValueError)):
            bad = make_valid_observations()
            bad["bottom_1"]["ammo"] = "ten"
            build_timeline_report(bad)

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(build_timeline_report, "game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
