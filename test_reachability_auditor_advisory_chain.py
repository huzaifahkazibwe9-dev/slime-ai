#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for reachability_auditor.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from reachability_auditor import trace_lane
from occupancy_mask import build_occupancy_mask


def _make_synthetic_board(size=6, colour="red"):
    """Minimal valid rectangular colour board with some empty cells."""
    board = [[colour if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]
    board[0][0] = colour
    return board


class ReachabilityAuditorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.first_cell = (0, 0)
        self.direction = "right"
        self.target_colour = "red"
        # Separate board for occupancy (independent)
        self.occupancy_board = [
            ["cyan", None, "cyan", None, "cyan", None],
            [None, "cyan", None, "cyan", None, "cyan"],
            ["cyan", None, "cyan", None, "cyan", None],
            [None, "cyan", None, "cyan", None, "cyan"],
            ["cyan", None, "cyan", None, "cyan", None],
            [None, "cyan", None, "cyan", None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_reachability_auditor_advisory_chain(self):
        """Extend synthetic offline pipeline with reachability_auditor.trace_lane
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory lane report (no gameplay_verified or game_taps_enabled claimed),
        inputs not mutated, occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        # Valid synthetic board produces advisory lane analysis
        result = trace_lane(self.board, self.first_cell, self.direction, self.target_colour)
        self.assertIn(result["status"], (
            "EXPOSED_MATCHING_RUN",
            "NO_MATCHING_TILES",
            "BLOCKED_BY_DIFFERENT_COLOUR",
            "MATCHING_RUN_THEN_BLOCKED",
        ))
        self.assertEqual(result["target_colour"], self.target_colour)
        self.assertIsInstance(result["exposed_matching_cells"], list)
        self.assertGreaterEqual(result["lane_length"], 1)
        # No verification flags claimed
        self.assertNotIn("gameplay_verified", result)
        self.assertNotIn("game_taps_enabled", result)
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("game_taps_enabled", False))

        # Inputs are never mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 6)
        self.assertEqual(occupancy["height"], 6)
        self.assertGreaterEqual(occupancy["foreground_total"], 0)

        # Fail-closed checks
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(None, self.first_cell, self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane("not-a-list", self.first_cell, self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane([], self.first_cell, self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane([[]], self.first_cell, self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane([["red"], "not-a-list"], self.first_cell, self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane([["red", "blue"], ["red"]], self.first_cell, self.direction, self.target_colour)  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            trace_lane([["red", 1]], (0, 0), "right", "red")  # non-string cell
        with self.assertRaises((TypeError, ValueError)):
            trace_lane([["red", True]], (0, 0), "right", "red")  # bool as cell
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.board, "not-a-cell", self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.board, (0, 0), "invalid", self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.board, (0, 0), self.direction, "")
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.board, (0, 0), self.direction, 123)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.board, (-1, 0), self.direction, self.target_colour)  # out of bounds


if __name__ == "__main__":
    unittest.main()
