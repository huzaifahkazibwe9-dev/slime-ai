#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → region_detector.find_connected_regions → region_graph.build_region_graph
→ edge_confidence.analyze_board.

Extends the longest pure in-memory advisory chain with edge-confidence
analysis on a synthetic incomplete board. Confirms structural results only
(grid_size, boundary_cells, interior_cells, cells; tile_removals_verified=False,
board_transition_verified=False, game_taps_enabled=False), source board unchanged,
no mutation of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from region_detector import find_connected_regions
from region_graph import build_region_graph
from edge_confidence import analyze_board
import main


class LongestAdvisoryChainWithEdgeConfidenceTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_edge_confidence(self):
        board = [
            ["red", "red", "cyan", "cyan"],
            ["cyan", "red", "cyan", "blue"],
            ["cyan", "cyan", "blue", "blue"],
        ]
        original_board = copy.deepcopy(board)

        # Prior steps in the chain (structural only)
        prior_regions = find_connected_regions(board)
        self.assertIsInstance(prior_regions, list)

        graph = build_region_graph(board)
        self.assertIsInstance(graph, dict)
        self.assertGreaterEqual(graph.get("region_count", 0), 1)
        self.assertFalse(graph.get("gameplay_verified", True))
        self.assertFalse(graph.get("game_taps_enabled", True))

        report = analyze_board(board)
        self.assertIsInstance(report, dict)
        self.assertIn("grid_size", report)
        self.assertEqual(report["grid_size"], [3, 4])
        self.assertIn("total_cells", report)
        self.assertEqual(report["total_cells"], 12)
        self.assertIn("boundary_cells", report)
        self.assertIn("interior_cells", report)
        self.assertIn("cells", report)
        self.assertEqual(len(report["cells"]), 3)
        self.assertEqual(len(report["cells"][0]), 4)

        # Explicit advisory flags
        self.assertFalse(report.get("tile_removals_verified", True))
        self.assertFalse(report.get("board_transition_verified", True))
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertTrue(report.get("all_cells_preserved", False))

        # Source data unchanged
        self.assertEqual(board, original_board)

        # Fail-closed on malformed inputs
        with self.assertRaises(TypeError):
            analyze_board(None)
        with self.assertRaises(TypeError):
            analyze_board("not a board")
        with self.assertRaises(ValueError):
            analyze_board([])
        with self.assertRaises(ValueError):
            analyze_board([[]])
        with self.assertRaises(TypeError):
            analyze_board([[1, 2], [3, 4]])
        with self.assertRaises(ValueError):
            analyze_board([["red", ""], ["blue", "green"]])  # empty colour label
        with self.assertRaises(TypeError):
            analyze_board([["red", None], ["blue", "green"]])  # None not allowed

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_single_cell_board(self):
        report = analyze_board([["green"]])
        self.assertEqual(report["grid_size"], [1, 1])
        self.assertEqual(report["total_cells"], 1)
        self.assertEqual(report["boundary_cells"], 1)
        self.assertEqual(report["interior_cells"], 0)
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["all_cells_preserved"])


if __name__ == "__main__":
    unittest.main()
