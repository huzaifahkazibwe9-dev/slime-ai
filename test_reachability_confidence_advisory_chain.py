#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for reachability_confidence.annotate_report.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from reachability_confidence import annotate_report, observation_confidence
from occupancy_mask import build_occupancy_mask


def _make_synthetic_report():
    """Minimal valid reachability report matching a 2x2 confidence matrix."""
    return {
        "board_dimensions": [2, 2],
        "results": [
            {
                "position_id": "P1",
                "scenarios": [
                    {
                        "target_colour": "red",
                        "status": "EXPOSED_MATCHING_RUN",
                        "lane_cells": [
                            {"row": 0, "column": 0},
                            {"row": 0, "column": 1},
                        ],
                    }
                ],
            }
        ],
    }


class ReachabilityConfidenceAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.report = _make_synthetic_report()
        self.original_report = copy.deepcopy(self.report)
        self.confidence_matrix = [
            ["confirmed", "provisional"],
            ["requires_confirmation", "provisional"],
        ]
        self.original_matrix = copy.deepcopy(self.confidence_matrix)
        # Independent board for occupancy chain
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_reachability_confidence_advisory_chain(self):
        """Extend synthetic offline pipeline with reachability_confidence.annotate_report
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory annotation (gameplay_verified and game_taps_enabled remain False,
        confidence_verification_enabled False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures. Offline/advisory only.
        """
        # Valid synthetic report + matrix produces advisory annotation
        annotated = annotate_report(self.report, self.confidence_matrix)
        self.assertIs(annotated, self.report)  # mutates in place
        audit = annotated["confidence_audit"]
        self.assertFalse(audit["gameplay_verified"])
        self.assertFalse(audit["game_taps_enabled"])
        self.assertFalse(audit["confidence_verification_enabled"])
        self.assertGreaterEqual(audit["annotated_scenarios"], 0)
        self.assertIsInstance(audit["board_cell_counts"], dict)

        # Inputs (original copies) are never mutated beyond the expected annotation
        self.assertEqual(self.original_matrix, self.confidence_matrix)  # matrix not mutated
        # report is annotated; original_report remains clean
        self.assertNotIn("confidence_audit", self.original_report)

        # Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)
        self.assertGreaterEqual(occupancy["foreground_total"], 0)

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed checks on annotate_report
        with self.assertRaises(TypeError):
            annotate_report(None, self.confidence_matrix)
        with self.assertRaises(TypeError):
            annotate_report([], self.confidence_matrix)
        with self.assertRaises(TypeError):
            annotate_report(self.report, None)
        with self.assertRaises(TypeError):
            annotate_report(self.report, "not-a-list")
        with self.assertRaises(ValueError):
            annotate_report(self.report, [])
        with self.assertRaises(ValueError):
            annotate_report(self.report, [[]])  # empty width
        with self.assertRaises(ValueError):
            annotate_report(self.report, [["a"], ["b", "c"]])  # non-rectangular
        with self.assertRaises(ValueError):
            bad_report = copy.deepcopy(self.report)
            bad_report["board_dimensions"] = [3, 2]
            annotate_report(bad_report, self.confidence_matrix)

        # Fail-closed on observation_confidence as well
        with self.assertRaises(TypeError):
            observation_confidence(None)
        with self.assertRaises(ValueError):
            observation_confidence([])
        with self.assertRaises(ValueError):
            observation_confidence([[]])
        with self.assertRaises(TypeError):
            observation_confidence([[None]])
        with self.assertRaises(ValueError):
            observation_confidence([["  "]])


if __name__ == "__main__":
    unittest.main()
