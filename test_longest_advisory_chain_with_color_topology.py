#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → region_lane_mapper.map_lane_regions → occupancy_mask.build_occupancy_mask
→ color_topology.analyze_board.

Extends the longest pure in-memory advisory chain with colour-component topology
analysis on a synthetic incomplete board. Confirms structural results only
(grid_size, total_cells, colour_counts, components, checks; gameplay_verified=False,
pixel_removal_verified=False, game_taps_enabled=False), source data unchanged,
no mutation of inputs, fail-closed on malformed inputs (TypeError/ValueError),
and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from region_detector import find_connected_regions
from region_graph import build_region_graph
from edge_confidence import analyze_board as analyze_edge
from region_lane_mapper import map_lane_regions
from occupancy_mask import build_occupancy_mask
from color_topology import analyze_board as analyze_topology
import main


class LongestAdvisoryChainWithColorTopologyTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_color_topology(self):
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

        edge_report = analyze_edge(board)
        self.assertIsInstance(edge_report, dict)
        self.assertEqual(edge_report["grid_size"], [3, 4])
        self.assertFalse(edge_report.get("tile_removals_verified", True))
        self.assertFalse(edge_report.get("board_transition_verified", True))
        self.assertFalse(edge_report.get("game_taps_enabled", True))

        # Minimal synthetic reachability for the prior mapper step
        synthetic_reachability = {
            "results": [
                {
                    "position_id": "synthetic-pos-0",
                    "direction": "right",
                    "first_cell": [0, 0],
                    "observed_colour": "red",
                    "observed_ammo": 1,
                    "identity_verified": False,
                    "scenarios": [
                        {
                            "target_colour": "red",
                            "status": "EXPOSED_MATCHING_RUN",
                            "exposed_matching_cells": [
                                {"row": 0, "column": 0, "colour": "red"},
                                {"row": 0, "column": 1, "colour": "red"},
                            ],
                            "matching_tiles_behind_blocker": [],
                            "lane_cells": [
                                {"row": 0, "column": 0, "colour": "red"},
                                {"row": 0, "column": 1, "colour": "red"},
                            ],
                            "first_blocker": None,
                        }
                    ],
                }
            ]
        }
        original_reach = copy.deepcopy(synthetic_reachability)

        confidence = [
            ["requires_confirmation", "requires_confirmation", "requires_confirmation", "requires_confirmation"],
            ["requires_confirmation", "provisional", "provisional", "requires_confirmation"],
            ["requires_confirmation", "requires_confirmation", "requires_confirmation", "requires_confirmation"],
        ]

        lane_report = map_lane_regions(board, graph, synthetic_reachability, confidence)
        self.assertIsInstance(lane_report, dict)
        self.assertEqual(lane_report["grid_size"], [3, 4])
        self.assertFalse(lane_report.get("gameplay_verified", True))
        self.assertFalse(lane_report.get("game_taps_enabled", True))

        mask_report = build_occupancy_mask(board)
        self.assertIsInstance(mask_report, dict)
        self.assertEqual(mask_report["width"], 4)
        self.assertEqual(mask_report["height"], 3)
        self.assertFalse(mask_report.get("verified", True))

        # New step: colour topology analysis
        topology = analyze_topology(board)
        self.assertIsInstance(topology, dict)
        self.assertEqual(topology["grid_size"], [3, 4])
        self.assertEqual(topology["total_cells"], 12)
        self.assertIn("colour_counts", topology)
        self.assertIn("components", topology)
        self.assertGreater(len(topology["components"]), 0)
        self.assertIn("checks", topology)
        self.assertTrue(topology["checks"]["all_cells_accounted_for"])
        self.assertFalse(topology.get("gameplay_verified", True))
        self.assertFalse(topology.get("pixel_removal_verified", True))
        self.assertFalse(topology.get("game_taps_enabled", True))

        # Source data unchanged
        self.assertEqual(board, original_board)
        self.assertEqual(synthetic_reachability, original_reach)

        # Fail-closed on malformed inputs
        with self.assertRaises(TypeError):
            analyze_topology(None)
        with self.assertRaises(TypeError):
            analyze_topology("not-a-board")
        with self.assertRaises(ValueError):
            analyze_topology([])
        with self.assertRaises(ValueError):
            analyze_topology([[]])
        with self.assertRaises(TypeError):
            analyze_topology([[None]])  # requires string colour labels

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_minimal_valid_topology(self):
        board = [["red"]]
        report = analyze_topology(board)
        self.assertEqual(report["grid_size"], [1, 1])
        self.assertEqual(report["total_cells"], 1)
        self.assertEqual(len(report["components"]), 1)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
