#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for evidence_coordinator.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from evidence_coordinator import audit_transition
from occupancy_mask import build_occupancy_mask


def _make_synthetic_board(size=6, colour="red"):
    """Minimal valid rectangular colour board with some empty cells.
    Size >= 5 required for EDGE_WIDTH=2 edge checks.
    """
    board = [[colour if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]
    board[0][0] = colour
    return board


class EvidenceCoordinatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.previous = _make_synthetic_board()
        self.current = copy.deepcopy(self.previous)
        # Introduce a single interior change for a non-suspicious transition
        self.current[3][3] = "blue"
        self.original_previous = copy.deepcopy(self.previous)
        self.original_current = copy.deepcopy(self.current)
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

    def test_synthetic_evidence_coordinator_advisory_chain(self):
        """Extend synthetic offline pipeline with evidence_coordinator.audit_transition
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory transition report (transition_verified, tile_removals_verified
        and game_taps_enabled remain False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        # Valid synthetic boards produce advisory transition report
        result = audit_transition(self.previous, self.current)
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertIn(result["status"], (
            "UNCHANGED",
            "SUSPICIOUS_EDGE_ONLY_CHANGE",
            "INTERIOR_CHANGE_REQUIRES_REVIEW",
            "EDGE_CHANGE_REQUIRES_REVIEW",
        ))
        self.assertGreaterEqual(result["changed_cells"], 1)
        self.assertIsInstance(result["changes"], list)

        # Inputs are never mutated
        self.assertEqual(self.previous, self.original_previous)
        self.assertEqual(self.current, self.original_current)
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
            audit_transition(None, self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(self.previous, None)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition("not-a-list", self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([], self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([[]], self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([["red"], "not-a-list"], self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([["red", "blue"], ["red"]], self.current)  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([["red", 1]], [["red", 1]])  # non-string cell
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([["red", True]], [["red", True]])  # bool as cell


if __name__ == "__main__":
    unittest.main()
