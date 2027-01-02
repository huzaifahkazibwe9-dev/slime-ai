#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for region_lane_mapper.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from region_graph import build_region_graph
from region_lane_mapper import map_lane_regions, build_observation_confidence
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=4, colour="red"):
    """Minimal valid rectangular colour board with some empty cells."""
    board = [[colour if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]
    board[0][0] = colour
    return board


class RegionLaneMapperAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.graph = build_region_graph(self.board)
        self.original_graph = copy.deepcopy(self.graph)
        self.reachability = {
            "results": [{
                "position_id": "synthetic-pos",
                "direction": "up",
                "scenarios": [{
                    "target_colour": "red",
                    "status": "candidate",
                    "exposed_matching_cells": [
                        {"row": 0, "column": 0, "colour": "red"}
                    ],
                    "matching_tiles_behind_blocker": [],
                    "lane_cells": [],
                    "first_blocker": None,
                }],
            }]
        }
        self.original_reachability = copy.deepcopy(self.reachability)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_region_lane_mapper_advisory_chain(self):
        """Extend synthetic offline pipeline with map_lane_regions
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (gameplay_verified / game_taps_enabled /
        planning_authorized remain False), inputs not mutated, occupancy
        provisional, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        result = map_lane_regions(self.board, self.graph, self.reachability)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("planning_authorized", True))
        self.assertFalse(result.get("shooter_identity_verified", True))
        self.assertFalse(result.get("colour_mapping_verified", True))
        self.assertEqual(result.get("grid_size"), [4, 4])
        self.assertGreaterEqual(result.get("mapped_positions", 0), 1)
        self.assertGreaterEqual(result.get("mapped_cell_references", 0), 1)
        self.assertTrue(result["checks"]["region_coordinate_grid_matches_board"])

        # Source inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.graph, self.original_graph)
        self.assertEqual(self.reachability, self.original_reachability)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_build_observation_confidence_advisory(self):
        """build_observation_confidence produces provisional labels only."""
        board = [["red", "blue"], ["green", "yellow"]]
        original = copy.deepcopy(board)
        conf = build_observation_confidence(board)
        self.assertEqual(len(conf), 2)
        self.assertEqual(len(conf[0]), 2)
        # Boundary cells require confirmation; never confirmed
        self.assertIn("requires_confirmation", conf[0])
        self.assertNotIn("confirmed", str(conf))
        self.assertEqual(board, original)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any evaluation."""
        valid_board = self.board
        valid_graph = self.graph
        valid_reach = self.reachability

        with self.assertRaises(TypeError):
            map_lane_regions("not-a-list", valid_graph, valid_reach)

        with self.assertRaises(TypeError):
            map_lane_regions(valid_board, "not-a-dict", valid_reach)

        with self.assertRaises(TypeError):
            map_lane_regions(valid_board, valid_graph, "not-a-dict")

        with self.assertRaises(TypeError):
            map_lane_regions(valid_board, valid_graph, valid_reach, confidence="bad")

        with self.assertRaises(ValueError):
            map_lane_regions([], valid_graph, valid_reach)

        with self.assertRaises(ValueError):
            map_lane_regions([[]], valid_graph, valid_reach)

        bad_graph = copy.deepcopy(valid_graph)
        bad_graph["cell_region_ids"] = [[1]]  # wrong dimensions
        with self.assertRaises(ValueError):
            map_lane_regions(valid_board, bad_graph, valid_reach)

        # build_observation_confidence fail-closed
        with self.assertRaises(TypeError):
            build_observation_confidence("not-a-list")

        with self.assertRaises(ValueError):
            build_observation_confidence([])

        with self.assertRaises(TypeError):
            build_observation_confidence([[None]])

        with self.assertRaises(ValueError):
            build_observation_confidence([[""]])


if __name__ == "__main__":
    unittest.main()
