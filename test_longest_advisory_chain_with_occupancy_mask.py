#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → edge_confidence.analyze_board → region_lane_mapper.map_lane_regions
→ occupancy_mask.build_occupancy_mask.

Extends the longest pure in-memory advisory chain with provisional occupancy
mask generation on a synthetic incomplete board. Confirms structural results
only (width, height, mask, foreground_counts, verified=False), source data
unchanged, no mutation of inputs, fail-closed on malformed inputs
(TypeError/ValueError), and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from region_detector import find_connected_regions
from region_graph import build_region_graph
from edge_confidence import analyze_board
from region_lane_mapper import map_lane_regions
from occupancy_mask import build_occupancy_mask
import main


class LongestAdvisoryChainWithOccupancyMaskTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_occupancy_mask(self):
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

        edge_report = analyze_board(board)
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

        # New step: provisional occupancy mask
        mask_report = build_occupancy_mask(board)
        self.assertIsInstance(mask_report, dict)
        self.assertEqual(mask_report["width"], 4)
        self.assertEqual(mask_report["height"], 3)
        self.assertIn("mask", mask_report)
        self.assertEqual(len(mask_report["mask"]), 3)
        self.assertEqual(len(mask_report["mask"][0]), 4)
        self.assertIn("foreground_counts", mask_report)
        self.assertGreater(mask_report["foreground_total"], 0)
        self.assertFalse(mask_report.get("verified", True))  # always False

        # Source data unchanged
        self.assertEqual(board, original_board)
        self.assertEqual(synthetic_reachability, original_reach)

        # Fail-closed on malformed inputs
        with self.assertRaises(TypeError):
            build_occupancy_mask(None)
        with self.assertRaises(TypeError):
            build_occupancy_mask("not-a-board")
        with self.assertRaises(ValueError):
            build_occupancy_mask([])
        with self.assertRaises(ValueError):
            build_occupancy_mask([[]])

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_minimal_valid_mask(self):
        board = [["red"]]
        report = build_occupancy_mask(board)
        self.assertEqual(report["width"], 1)
        self.assertEqual(report["height"], 1)
        self.assertEqual(report["mask"], [[1]])
        self.assertFalse(report["verified"])
        self.assertEqual(report["foreground_total"], 1)


if __name__ == "__main__":
    unittest.main()
