#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for edge_change_guard.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from edge_change_guard import inspect_edge_changes
from occupancy_mask import build_occupancy_mask


def _make_synthetic_board(size=5, colour="white"):
    """Minimal valid rectangular colour board."""
    return [[colour for _ in range(size)] for _ in range(size)]


class EdgeChangeGuardAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)

    def test_synthetic_edge_change_guard_advisory_chain(self):
        """Extend synthetic offline pipeline with edge_change_guard.inspect_edge_changes
        chained to occupancy_mask on pure in-memory synthetic boards.
        Confirms advisory transition report (board_transition_verified and
        game_taps_enabled remain False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        previous = self.board
        current = copy.deepcopy(previous)
        # Single edge change (top-left corner)
        current[0][0] = "green"
        original_current = copy.deepcopy(current)

        report = inspect_edge_changes(previous, current)

        self.assertIsInstance(report, dict)
        self.assertEqual(report["status"], "EDGE_CHANGE_REQUIRES_VALIDATION")
        self.assertEqual(report["changed_cells"], 1)
        self.assertEqual(report["edge_changes"], 1)
        self.assertEqual(report["interior_changes"], 0)
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        # Explicit False is required (stronger than absence).

        # Inputs are never mutated
        self.assertEqual(previous, self.original_board)
        self.assertEqual(current, original_current)

        # Chain current board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(current)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 5)
        self.assertEqual(occupancy["height"], 5)

        # Unchanged boards are advisory UNCHANGED
        unchanged = inspect_edge_changes(previous, previous)
        self.assertEqual(unchanged["status"], "UNCHANGED")
        self.assertEqual(unchanged["changed_cells"], 0)
        self.assertFalse(unchanged["board_transition_verified"])
        self.assertFalse(unchanged["game_taps_enabled"])

        # Interior change is advisory and requires validation
        interior = copy.deepcopy(previous)
        interior[2][2] = "cyan"
        interior_report = inspect_edge_changes(previous, interior)
        self.assertEqual(
            interior_report["status"], "INTERIOR_CHANGE_REQUIRES_VALIDATION"
        )
        self.assertEqual(interior_report["interior_changes"], 1)
        self.assertFalse(interior_report["board_transition_verified"])
        self.assertFalse(interior_report["game_taps_enabled"])

        # Fail-closed checks
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(None, previous)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(previous, None)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes("not-a-board", previous)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([], previous)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(previous, [])
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([["white"]], [["white", "green"]])
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([["white", 123]], [["white", "green"]])
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([[""]], [[None]])

        # Occupancy still provisional after chain
        occupancy2 = build_occupancy_mask(previous)
        self.assertFalse(occupancy2["verified"])
        self.assertFalse(occupancy2.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
