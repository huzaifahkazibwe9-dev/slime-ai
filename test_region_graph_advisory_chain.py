#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for region_graph.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from region_graph import build_region_graph
from occupancy_mask import build_occupancy_mask


def _make_synthetic_board(size=4, colour="red"):
    """Minimal valid rectangular colour board with some empty cells."""
    board = [[colour if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]
    # Ensure at least one occupied cell
    board[0][0] = colour
    return board


class RegionGraphAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        # Separate board for occupancy (independent)
        self.occupancy_board = [["cyan", None, "cyan", None],
                                [None, "cyan", None, "cyan"],
                                ["cyan", None, "cyan", None],
                                [None, "cyan", None, "cyan"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_region_graph_advisory_chain(self):
        """Extend synthetic offline pipeline with region_graph.build_region_graph
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (gameplay_verified and game_taps_enabled remain
        False), inputs not mutated, occupancy provisional, and fail-closed
        TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        # Valid synthetic board produces advisory region graph
        result = build_region_graph(self.board)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertGreaterEqual(result["region_count"], 1)
        self.assertTrue(result["checks"]["all_occupied_cells_assigned"])
        self.assertTrue(result["checks"]["all_regions_nonempty"])
        self.assertTrue(result["checks"]["adjacency_is_symmetric"])
        self.assertTrue(result["checks"]["region_sizes_sum_to_board"])
        self.assertEqual(result["grid_size"], [4, 4])

        # Inputs are never mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 4)
        self.assertEqual(occupancy["height"], 4)
        self.assertGreaterEqual(occupancy["foreground_total"], 0)

        # Fail-closed checks
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph(None)
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([])
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([[]])
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([["red"], "not-a-list"])
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([["red", "blue"], ["red"]])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([["red", 1]])  # non-string colour
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([["red", ""]])  # empty colour
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([["red", True]])  # bool as colour


if __name__ == "__main__":
    unittest.main()
