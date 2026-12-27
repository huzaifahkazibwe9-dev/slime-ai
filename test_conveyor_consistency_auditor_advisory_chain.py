#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for conveyor_consistency_auditor.build_consistency_report.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from conveyor_consistency_auditor import build_consistency_report
from occupancy_mask import build_occupancy_mask


def make_valid_inputs():
    """Minimal valid synthetic timeline and original observations."""
    original = {
        "bottom_1": {"position_id": "bottom_1", "ammo": 10, "colour": "white"},
        "right_2": {"position_id": "right_2", "ammo": 8, "colour": "white"},
        "top_2": {"position_id": "top_2", "ammo": 5, "colour": "white"},
        "left_1": {"position_id": "left_1", "ammo": 5, "colour": "white"},
        "bottom_2": {"position_id": "bottom_2", "ammo": 12, "colour": "blue"},
        "right_1": {"position_id": "right_1", "ammo": 9, "colour": "blue"},
        "top_1": {"position_id": "top_1", "ammo": 4, "colour": "blue"},
        "left_2": {"position_id": "left_2", "ammo": 0, "colour": "blue"},
    }
    snapshots = [
        {
            "side": "bottom",
            "white_candidate": copy.deepcopy(original["bottom_1"]),
            "blue_cyan_candidate": copy.deepcopy(original["bottom_2"]),
        },
        {
            "side": "right",
            "white_candidate": copy.deepcopy(original["right_2"]),
            "blue_cyan_candidate": copy.deepcopy(original["right_1"]),
        },
        {
            "side": "top",
            "white_candidate": copy.deepcopy(original["top_2"]),
            "blue_cyan_candidate": copy.deepcopy(original["top_1"]),
        },
        {
            "side": "left",
            "white_candidate": copy.deepcopy(original["left_1"]),
            "blue_cyan_candidate": copy.deepcopy(original["left_2"]),
        },
    ]
    timeline = {
        "sequence": ["bottom", "right", "top", "left"],
        "snapshots": snapshots,
        "sequence_confirmed_by_user": False,
        "timestamps_known": False,
    }
    return timeline, original


class ConveyorConsistencyAuditorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.timeline, self.original = make_valid_inputs()
        self.original_timeline = copy.deepcopy(self.timeline)
        self.original_observations = copy.deepcopy(self.original)
        # Independent board for occupancy
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_conveyor_consistency_auditor_advisory_chain(self):
        """Extend synthetic offline pipeline with conveyor_consistency_auditor.build_consistency_report
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (identity_verified and gameplay_taps_enabled
        remain False, overall_status candidate-only), inputs not mutated, occupancy
        provisional, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        report = build_consistency_report(self.timeline, self.original)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["report_type"], "conveyor_consistency_audit")
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(report["overall_status"], "CONSISTENT_CANDIDATE_DATA")
        self.assertIn("limitations", report)
        # Explicit False is required (stronger than absence).

        # Inputs are never mutated
        self.assertEqual(self.timeline, self.original_timeline)
        self.assertEqual(self.original, self.original_observations)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report("not a dict", self.original)
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report(self.timeline, "not a dict")
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report(None, self.original)
        with self.assertRaises((TypeError, ValueError)):
            bad_timeline = copy.deepcopy(self.timeline)
            bad_timeline["snapshots"] = "not a list"
            build_consistency_report(bad_timeline, self.original)
        with self.assertRaises((TypeError, ValueError)):
            bad_original = copy.deepcopy(self.original)
            bad_original[""] = {"ammo": 1}  # empty position id
            build_consistency_report(self.timeline, bad_original)
        with self.assertRaises((TypeError, ValueError)):
            bad_original = copy.deepcopy(self.original)
            bad_original["bottom_1"] = "not a dict"
            build_consistency_report(self.timeline, bad_original)


if __name__ == "__main__":
    unittest.main()
