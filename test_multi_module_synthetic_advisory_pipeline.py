#!/usr/bin/env python3
"""Synthetic multi-module offline advisory pipeline regression.

Chains pure in-memory functions from occupancy_mask, region_graph,
color_components, and edge_confidence on a small synthetic board.
Confirms all outputs remain provisional/advisory, inputs are not mutated,
GAME_TAPS_ENABLED stays False, and fail-closed behaviour on malformed inputs.
No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask
from region_graph import build_region_graph
from color_components import find_components
from edge_confidence import analyze_board
import main


class MultiModuleSyntheticAdvisoryPipelineTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            ["blue", None, "green"],
            [None, "yellow", "yellow"],
        ]
        self.original = copy.deepcopy(self.board)

    def test_synthetic_multi_module_advisory_pipeline(self):
        """Chain occupancy, region graph, colour components and edge confidence
        on pure synthetic data. All results must stay advisory/provisional.
        """
        # Occupancy mask is always provisional
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 3)
        self.assertEqual(occupancy.get("width"), 3)

        # Region graph is structural only
        graph = build_region_graph(self.board)
        self.assertIsInstance(graph, dict)
        self.assertIn("regions", graph)
        self.assertGreater(graph.get("region_count", 0), 0)
        self.assertFalse(graph.get("game_taps_enabled", False))
        self.assertFalse(graph.get("gameplay_verified", False))

        # Colour components require non-None string labels; use a fully labelled board
        labelled = [["red", "red", "blue"], ["blue", "green", "green"], ["yellow", "yellow", "red"]]
        components = find_components(labelled)
        self.assertIsInstance(components, dict)
        self.assertIn("red", components)
        self.assertGreaterEqual(len(components["red"]), 1)
        # No verification flags claimed
        self.assertFalse(any(
            getattr(v, "gameplay_verified", False) for v in components.values()
        ))

        # Edge confidence requires non-None string labels
        edges = analyze_board(labelled)
        self.assertIsInstance(edges, dict)
        self.assertFalse(edges.get("tile_removals_verified", True))
        self.assertFalse(edges.get("board_transition_verified", True))
        self.assertFalse(edges.get("game_taps_enabled", True))
        self.assertTrue(edges.get("all_cells_preserved"))
        self.assertEqual(edges.get("total_cells"), 9)
        self.assertIsInstance(edges, dict)
        self.assertFalse(edges.get("tile_removals_verified", True))
        self.assertFalse(edges.get("board_transition_verified", True))
        self.assertFalse(edges.get("game_taps_enabled", True))
        self.assertTrue(edges.get("all_cells_preserved"))
        self.assertEqual(edges.get("total_cells"), 9)

        # Original board not mutated by any step
        self.assertEqual(self.board, self.original)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_board(self):
        """Each module rejects malformed boards with TypeError/ValueError
        before producing any advisory result.
        """
        bad_boards = [
            None,
            "not-a-board",
            [["red", 1]],          # non-string cell
            [["red", ""]],          # empty string
            [["red"], ["blue", "green"]],  # non-rectangular
        ]

        for bad in bad_boards:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises((TypeError, ValueError)):
                    build_occupancy_mask(bad)
                with self.assertRaises((TypeError, ValueError)):
                    build_region_graph(bad)
                with self.assertRaises((TypeError, ValueError)):
                    find_components(bad)
                with self.assertRaises((TypeError, ValueError)):
                    analyze_board(bad)

        # Safety still holds
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
