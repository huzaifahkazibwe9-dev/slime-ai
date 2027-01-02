#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → region_detector.find_connected_regions → region_graph.build_region_graph.

Extends the longest pure in-memory advisory chain with region-adjacency graph
construction on a synthetic incomplete board. Confirms structural results only
(region_count, adjacency_edges, checks; gameplay_verified=False,
game_taps_enabled=False), source board unchanged, no mutation of inputs,
fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from region_detector import find_connected_regions
from region_graph import build_region_graph
import main


class LongestAdvisoryChainWithRegionGraphTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_region_graph(self):
        board = [
            ["red", "red", "cyan", "cyan"],
            ["cyan", "red", "cyan", "blue"],
            ["cyan", "cyan", "blue", "blue"],
        ]
        original_board = copy.deepcopy(board)

        # Prior step in the chain (structural only)
        prior_regions = find_connected_regions(board)
        self.assertIsInstance(prior_regions, list)

        graph = build_region_graph(board)
        self.assertIsInstance(graph, dict)
        self.assertIn("region_count", graph)
        self.assertIn("regions", graph)
        self.assertIn("adjacency_edges", graph)
        self.assertIn("checks", graph)
        self.assertGreaterEqual(graph["region_count"], 1)
        self.assertIsInstance(graph["regions"], list)
        self.assertGreater(len(graph["regions"]), 0)
        for r in graph["regions"]:
            self.assertIn("id", r)
            self.assertIn("colour", r)
            self.assertIn("size", r)
            self.assertGreater(r["size"], 0)
            self.assertIn("neighbors", r)

        # Explicit advisory flags
        self.assertFalse(graph.get("gameplay_verified", True))
        self.assertFalse(graph.get("game_taps_enabled", True))

        # Checks present and True for this well-formed board
        checks = graph["checks"]
        self.assertTrue(checks.get("all_occupied_cells_assigned", False))
        self.assertTrue(checks.get("all_regions_nonempty", False))
        self.assertTrue(checks.get("adjacency_is_symmetric", False))

        # Source data unchanged
        self.assertEqual(board, original_board)

        # Fail-closed on malformed inputs
        with self.assertRaises(TypeError):
            build_region_graph(None)
        with self.assertRaises(TypeError):
            build_region_graph("not a board")
        with self.assertRaises(ValueError):
            build_region_graph([])
        with self.assertRaises(ValueError):
            build_region_graph([[]])
        with self.assertRaises(TypeError):
            build_region_graph([[1, 2], [3, 4]])
        with self.assertRaises(ValueError):
            build_region_graph([["red", ""], ["blue", "green"]])  # empty colour label

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_empty_and_single_cell_boards(self):
        # Single occupied cell
        single_graph = build_region_graph([["green"]])
        self.assertEqual(single_graph["region_count"], 1)
        self.assertEqual(single_graph["regions"][0]["colour"], "green")
        self.assertEqual(single_graph["regions"][0]["size"], 1)
        self.assertFalse(single_graph["gameplay_verified"])
        self.assertFalse(single_graph["game_taps_enabled"])

        # All None (empty occupied)
        empty_graph = build_region_graph([[None, None], [None, None]])
        self.assertEqual(empty_graph["region_count"], 0)
        self.assertEqual(empty_graph["occupied_cells"], 0)
        self.assertFalse(empty_graph["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
