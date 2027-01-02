#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression: edge_confidence.analyze_board
chained to reachability_confidence.observation_confidence / annotate_report
and occupancy_mask.build_occupancy_mask.

Pure in-memory synthetic data only. Confirms advisory results only
(no gameplay flags claimed), inputs not mutated beyond intended annotation,
occupancy provisional, and fail-closed TypeError/ValueError on malformed inputs.
No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from edge_confidence import analyze_board
from reachability_confidence import annotate_report, observation_confidence
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=4, fill="cyan", accent="red"):
    """Minimal rectangular colour board with a non-boundary accent cell."""
    board = [[fill] * size for _ in range(size)]
    # Interior cell so edge vs interior confidence differs
    if size >= 3:
        board[1][1] = accent
    return board


def _make_synthetic_reachability_report(height, width):
    """Minimal reachability-style report matching board dimensions."""
    return {
        "board_dimensions": [width, height],
        "game_taps_enabled": False,
        "results": [
            {
                "position_id": "synthetic-top-0",
                "scenarios": [
                    {
                        "target_colour": "red",
                        "planning_eligible": False,
                        "lane_cells": [
                            {"row": 0, "column": 0},
                            {"row": 1, "column": 0},
                            {"row": 1, "column": 1},
                        ],
                    }
                ],
            }
        ],
    }


class EdgeReachabilityConfidenceOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.height = len(self.board)
        self.width = len(self.board[0])
        self.report = _make_synthetic_reachability_report(self.height, self.width)
        self.original_report = copy.deepcopy(self.report)

    def test_synthetic_edge_to_reachability_confidence_to_occupancy_chain(self):
        """Chain analyze_board -> observation_confidence -> annotate_report
        -> build_occupancy_mask on pure in-memory synthetic data.

        Confirms:
        - edge_confidence report is advisory (game_taps_enabled /
          tile_removals_verified / board_transition_verified false)
        - observation_confidence is structural only (boundary requires_confirmation,
          interior provisional; never confirmed from screenshots)
        - annotate_report stays advisory (gameplay_verified and
          confidence_verification_enabled remain False)
        - occupancy provisional (verified=False)
        - board input not mutated; report only gains confidence annotation
        - main.GAME_TAPS_ENABLED remains False
        """
        # Edge confidence on synthetic board
        edge_report = analyze_board(self.board)
        self.assertIsInstance(edge_report, dict)
        self.assertFalse(edge_report["game_taps_enabled"])
        self.assertFalse(edge_report["tile_removals_verified"])
        self.assertFalse(edge_report["board_transition_verified"])
        self.assertTrue(edge_report["all_cells_preserved"])
        self.assertEqual(edge_report["grid_size"], [self.height, self.width])
        self.assertEqual(edge_report["total_cells"], self.height * self.width)
        self.assertGreater(edge_report["boundary_cells"], 0)
        self.assertGreater(edge_report["interior_cells"], 0)

        # Board must not be mutated by edge analysis
        self.assertEqual(self.board, self.original_board)

        # Observation confidence derived from the same synthetic board
        confidence_matrix = observation_confidence(self.board)
        self.assertIsInstance(confidence_matrix, list)
        self.assertEqual(len(confidence_matrix), self.height)
        self.assertEqual(len(confidence_matrix[0]), self.width)
        # Boundary cells require confirmation; interior is provisional only
        self.assertEqual(confidence_matrix[0][0], "requires_confirmation")
        self.assertEqual(confidence_matrix[1][1], "provisional")
        # Never promote screenshot-derived cells to confirmed
        for row in confidence_matrix:
            for status in row:
                self.assertIn(status, ("requires_confirmation", "provisional"))
                self.assertNotEqual(status, "confirmed")

        # Board still unchanged
        self.assertEqual(self.board, self.original_board)

        # Annotate reachability report with the confidence matrix
        annotated = annotate_report(self.report, confidence_matrix)
        self.assertIs(annotated, self.report)  # in-place annotation
        audit = annotated["confidence_audit"]
        self.assertFalse(audit["gameplay_verified"])
        self.assertFalse(audit["game_taps_enabled"])
        self.assertFalse(audit["confidence_verification_enabled"])
        self.assertGreaterEqual(audit["annotated_scenarios"], 1)
        self.assertIsInstance(audit["board_cell_counts"], dict)

        # Lane cells received confidence_status labels
        lane_cells = annotated["results"][0]["scenarios"][0]["lane_cells"]
        self.assertEqual(lane_cells[0]["confidence_status"], "requires_confirmation")
        self.assertEqual(lane_cells[2]["confidence_status"], "provisional")

        # Original report snapshot remains free of annotation
        self.assertNotIn("confidence_audit", self.original_report)

        # Occupancy mask remains provisional
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), self.height)
        self.assertEqual(occupancy.get("width"), self.width)

        # Board still unchanged after occupancy
        self.assertEqual(self.board, self.original_board)

        # Global safety invariant
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))

    def test_fail_closed_on_invalid_inputs(self):
        # edge_confidence rejects bad boards
        with self.assertRaises((TypeError, ValueError)):
            analyze_board("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["red"], "not-a-row"])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["red", "blue"], ["red"]])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([[""]])  # empty colour label

        # observation_confidence rejects bad boards
        with self.assertRaises((TypeError, ValueError)):
            observation_confidence("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            observation_confidence([])
        with self.assertRaises((TypeError, ValueError)):
            observation_confidence([["red"], ["red", "blue"]])
        with self.assertRaises((TypeError, ValueError)):
            observation_confidence([[1, 2], [3, 4]])  # non-string cells

        # annotate_report rejects bad report / matrix
        with self.assertRaises((TypeError, ValueError)):
            annotate_report("not-a-dict", [["provisional"]])
        with self.assertRaises((TypeError, ValueError)):
            annotate_report({"board_dimensions": [1, 1]}, [])
        with self.assertRaises((TypeError, ValueError)):
            annotate_report(
                {"board_dimensions": [2, 2], "results": []},
                [["provisional"]],  # dimension mismatch
            )

        # occupancy rejects bad boards
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
