#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for edge_confidence.analyze_board.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from edge_confidence import analyze_board
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=35, colour="cyan"):
    """Minimal valid rectangular colour board."""
    return [[colour] * size for _ in range(size)]


class EdgeConfidenceAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)

    def test_synthetic_analyze_board_advisory_chain(self):
        """Extend synthetic offline pipeline with edge_confidence.analyze_board
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (game_taps_enabled, tile_removals_verified,
        board_transition_verified false; all_cells_preserved true),
        inputs not mutated, occupancy provisional (verified=False),
        and fail-closed TypeError/ValueError on invalid inputs. No private fixtures.
        Offline/advisory only.
        """
        report = analyze_board(self.board)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertTrue(report["all_cells_preserved"])
        self.assertEqual(report["total_cells"], 35 * 35)
        self.assertEqual(report["grid_size"], [35, 35])
        self.assertGreater(report["boundary_cells"], 0)
        self.assertGreater(report["interior_cells"], 0)

        # Inputs are never mutated
        self.assertEqual(self.board, self.original_board)

        # Chain board to occupancy_mask
        occupancy = build_occupancy_mask(self.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)
        self.assertEqual(occupancy["foreground_total"], 0)  # all cyan background

        # Fail-closed checks
        with self.assertRaises(TypeError):
            analyze_board(None)
        with self.assertRaises(TypeError):
            analyze_board("not-a-board")
        with self.assertRaises(TypeError):
            analyze_board({"rows": []})
        with self.assertRaises(TypeError):
            analyze_board((["a"], ["b"]))
        with self.assertRaises(ValueError):
            analyze_board([])
        with self.assertRaises(ValueError):
            analyze_board([[]])
        with self.assertRaises(TypeError):
            analyze_board([[1, 2], [3, 4]])  # non-string cells
        with self.assertRaises(ValueError):
            analyze_board([["a", "b"], ["c"]])  # ragged

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("tile_removals_verified", False))
        self.assertFalse(report.get("board_transition_verified", False))


if __name__ == "__main__":
    unittest.main()
