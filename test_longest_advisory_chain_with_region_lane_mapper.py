#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → region_detector.find_connected_regions → region_graph.build_region_graph
→ edge_confidence.analyze_board → region_lane_mapper.map_lane_regions.

Extends the longest pure in-memory advisory chain with region-lane mapping
on a synthetic incomplete board and minimal synthetic reachability. Confirms
structural results only (grid_size, region_count, mapped_positions,
gameplay_verified=False, game_taps_enabled=False, etc.), source data unchanged,
no mutation of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from region_detector import find_connected_regions
from region_graph import build_region_graph
from edge_confidence import analyze_board
from region_lane_mapper import map_lane_regions
import main


class LongestAdvisoryChainWithRegionLaneMapperTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_region_lane_mapper(self):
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

        # Minimal synthetic reachability for the chain (structural only; no live claims)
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

        # Optional synthetic confidence grid matching board dimensions
        confidence = [
            ["requires_confirmation", "requires_confirmation", "requires_confirmation", "requires_confirmation"],
            ["requires_confirmation", "provisional", "provisional", "requires_confirmation"],
            ["requires_confirmation", "requires_confirmation", "requires_confirmation", "requires_confirmation"],
        ]

        report = map_lane_regions(board, graph, synthetic_reachability, confidence)
        self.assertIsInstance(report, dict)
        self.assertIn("grid_size", report)
        self.assertEqual(report["grid_size"], [3, 4])
        self.assertIn("region_count", report)
        self.assertGreaterEqual(report["region_count"], 1)
        self.assertIn("mapped_positions", report)
        self.assertGreaterEqual(report["mapped_positions"], 1)
        self.assertIn("positions", report)
        self.assertIn("checks", report)
        self.assertTrue(report["checks"].get("region_coordinate_grid_matches_board", False))

        # Explicit advisory flags
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("shooter_identity_verified", True))
        self.assertFalse(report.get("colour_mapping_verified", True))
        self.assertFalse(report.get("planning_authorized", True))
        self.assertFalse(report.get("game_taps_enabled", True))

        # Source data unchanged
        self.assertEqual(board, original_board)
        self.assertEqual(synthetic_reachability, original_reach)

        # Fail-closed on malformed inputs (subset of known cases)
        with self.assertRaises(TypeError):
            map_lane_regions(None, graph, synthetic_reachability)
        with self.assertRaises(TypeError):
            map_lane_regions(board, None, synthetic_reachability)
        with self.assertRaises(TypeError):
            map_lane_regions(board, graph, None)
        with self.assertRaises(ValueError):
            map_lane_regions([], graph, synthetic_reachability)

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_minimal_valid_mapping(self):
        board = [["red"]]
        graph = build_region_graph(board)
        reach = {
            "results": [{
                "position_id": "p0",
                "scenarios": [{
                    "exposed_matching_cells": [{"row": 0, "column": 0, "colour": "red"}],
                    "matching_tiles_behind_blocker": [],
                    "lane_cells": [],
                    "first_blocker": None,
                }]
            }]
        }
        report = map_lane_regions(board, graph, reach)
        self.assertEqual(report["grid_size"], [1, 1])
        self.assertEqual(report["region_count"], 1)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
