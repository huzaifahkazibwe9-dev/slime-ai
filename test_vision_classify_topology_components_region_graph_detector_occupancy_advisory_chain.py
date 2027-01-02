#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression:
vision.classify_rgb → color_topology.analyze_board → color_components.find_components
→ region_graph.build_region_graph → region_detector.find_connected_regions
→ occupancy_mask.

Pure in-memory RGB classification assembled into a board, topology analyzed
(advisory only), connected components found (structural only), region graph built
(regions, adjacency, checks remain advisory), connected regions detected
(structural only), then provisional occupancy mask built.
Confirms no mutation of source board, structural results only, fail-closed on
malformed inputs, and no gameplay verification or taps claimed.
GAME_TAPS_ENABLED remains False. No private fixtures or fabricated evidence.
Offline/advisory only.
"""

import copy
import unittest

from vision import classify_rgb
from color_topology import analyze_board
from color_components import find_components
from region_graph import build_region_graph
from region_detector import find_connected_regions
from occupancy_mask import build_occupancy_mask
import main


class VisionClassifyTopologyComponentsRegionGraphDetectorOccupancyAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_produces_advisory_results(self):
        # Pure synthetic RGB samples.
        samples = [
            (255, 0, 0),    # red
            (255, 0, 0),    # red (adjacent)
            (0, 255, 0),    # green (background for detector default cyan, but green != cyan)
            (0, 0, 255),    # blue
        ]
        labels = [classify_rgb(rgb) for rgb in samples]
        self.assertEqual(labels, ["red", "red", "green", "blue"])

        # Assemble 2x2 board.
        board = [
            [labels[0], labels[1]],
            [labels[2], labels[3]],
        ]
        original_board = copy.deepcopy(board)

        topology = analyze_board(board)
        self.assertIsInstance(topology, dict)
        self.assertFalse(topology.get("gameplay_verified", False))
        self.assertFalse(topology.get("pixel_removal_verified", False))
        self.assertFalse(topology.get("game_taps_enabled", False))
        self.assertIn("components", topology)
        self.assertGreaterEqual(len(topology["components"]), 1)
        self.assertEqual(board, original_board)  # not mutated

        components = find_components(board)
        self.assertIsInstance(components, dict)
        self.assertIn("red", components)
        self.assertEqual(components["red"][0]["size"], 2)
        self.assertEqual(board, original_board)

        graph = build_region_graph(board)
        self.assertIsInstance(graph, dict)
        self.assertEqual(graph["total_cells"], 4)
        self.assertEqual(graph["region_count"], 3)  # red region of 2, green, blue
        self.assertTrue(graph["checks"]["all_occupied_cells_assigned"])
        self.assertTrue(graph["checks"]["all_regions_nonempty"])
        self.assertFalse(graph.get("gameplay_verified", False))
        self.assertFalse(graph.get("game_taps_enabled", False))
        self.assertEqual(board, original_board)  # not mutated

        regions = find_connected_regions(board, background="cyan")
        self.assertIsInstance(regions, list)
        self.assertGreaterEqual(len(regions), 1)
        # Structural only; no verification flags on individual regions
        for region in regions:
            self.assertIn("colour", region)
            self.assertIn("size", region)
            self.assertGreater(region["size"], 0)
        self.assertEqual(board, original_board)  # not mutated

        occupancy = build_occupancy_mask(board)
        self.assertEqual(occupancy["verified"], False)
        self.assertEqual(occupancy["foreground_total"], 3)
        self.assertIn("red", occupancy["foreground_counts"])
        self.assertIn("blue", occupancy["foreground_counts"])
        self.assertNotIn("green", occupancy["foreground_counts"])
        self.assertEqual(board, original_board)  # still not mutated

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            analyze_board(None)
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red"], "not-a-list"])
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph(None)
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([[]])
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions(None)
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([[]])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb([1, 2])  # wrong length

    def test_main_taps_still_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
