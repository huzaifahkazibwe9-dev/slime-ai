#!/usr/bin/env python3
"""Additional edge-case regressions for region_lane_mapper.map_lane_regions.

Covers non-list board / graph / reachability / confidence (TypeError),
empty board / non-rectangular board / missing or dimension-mismatched
cell_region_ids / confidence grid (ValueError), invalid cell coordinates
in scenarios (ValueError for non-int or out-of-bounds), and pure synthetic
advisory path that leaves inputs unmutated with game_taps_enabled=False
and GAME_TAPS_ENABLED remaining False. Offline/advisory only.
No private fixtures or live-game claims.
"""

import copy
import unittest

import main
from region_graph import build_region_graph
from region_lane_mapper import map_lane_regions


class AdditionalRegionLaneMapperEdgeCases(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "green", "red"],
            ["blue", "blue", "green"],
        ]
        self.graph = build_region_graph(self.board)
        self.reachability = {
            "results": [{
                "position_id": "test",
                "scenarios": [{
                    "target_colour": "red",
                    "exposed_matching_cells": [
                        {"row": 0, "column": 0, "colour": "red"}
                    ],
                    "matching_tiles_behind_blocker": [],
                    "lane_cells": [],
                    "first_blocker": None,
                }],
            }]
        }
        self.confidence = [
            ["requires_confirmation", "provisional", "requires_confirmation"],
            ["provisional", "provisional", "provisional"],
        ]
        self.original_board = copy.deepcopy(self.board)
        self.original_graph = copy.deepcopy(self.graph)
        self.original_reach = copy.deepcopy(self.reachability)

    def test_non_list_board_raises_type_error(self):
        for bad in (None, "board", {}, 42, True):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    map_lane_regions(bad, self.graph, self.reachability)

    def test_non_dict_graph_raises_type_error(self):
        for bad in (None, "graph", [], 1, False):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    map_lane_regions(self.board, bad, self.reachability)

    def test_non_dict_reachability_raises_type_error(self):
        for bad in (None, "reach", [], 42, True):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    map_lane_regions(self.board, self.graph, bad)

    def test_non_list_confidence_raises_type_error(self):
        for bad in ("conf", {}, 1, True):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    map_lane_regions(
                        self.board, self.graph, self.reachability, bad
                    )

    def test_empty_board_raises_value_error(self):
        with self.assertRaises(ValueError):
            map_lane_regions([], self.graph, self.reachability)

    def test_non_rectangular_board_raises_value_error(self):
        bad_board = [["red", "blue"], ["red"]]
        with self.assertRaises(ValueError):
            map_lane_regions(bad_board, self.graph, self.reachability)

    def test_missing_or_invalid_region_grid_raises_value_error(self):
        bad_graph = copy.deepcopy(self.graph)
        del bad_graph["cell_region_ids"]
        with self.assertRaises(ValueError):
            map_lane_regions(self.board, bad_graph, self.reachability)

        bad_graph = copy.deepcopy(self.graph)
        bad_graph["cell_region_ids"] = [["a"]]  # wrong dimensions
        with self.assertRaises(ValueError):
            map_lane_regions(self.board, bad_graph, self.reachability)

        bad_graph = copy.deepcopy(self.graph)
        bad_graph["cell_region_ids"] = None
        with self.assertRaises(ValueError):
            map_lane_regions(self.board, bad_graph, self.reachability)

    def test_confidence_dimension_mismatch_raises_value_error(self):
        bad_conf = [["requires_confirmation"]]
        with self.assertRaises(ValueError):
            map_lane_regions(
                self.board, self.graph, self.reachability, bad_conf
            )

    def test_invalid_cell_coordinates_raise_value_error(self):
        bad_reach = copy.deepcopy(self.reachability)
        bad_reach["results"][0]["scenarios"][0]["exposed_matching_cells"] = [
            {"row": "0", "column": 0, "colour": "red"}
        ]
        with self.assertRaises(ValueError):
            map_lane_regions(self.board, self.graph, bad_reach)

        bad_reach = copy.deepcopy(self.reachability)
        bad_reach["results"][0]["scenarios"][0]["exposed_matching_cells"] = [
            {"row": 10, "column": 0, "colour": "red"}
        ]
        with self.assertRaises(ValueError):
            map_lane_regions(self.board, self.graph, bad_reach)

        bad_reach = copy.deepcopy(self.reachability)
        bad_reach["results"][0]["scenarios"][0]["exposed_matching_cells"] = [
            {"row": True, "column": 0, "colour": "red"}
        ]
        with self.assertRaises(ValueError):
            map_lane_regions(self.board, self.graph, bad_reach)

    def test_valid_synthetic_path_unmutated_safety_flags(self):
        report = map_lane_regions(
            self.board, self.graph, self.reachability, self.confidence
        )
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.graph, self.original_graph)
        self.assertEqual(self.reachability, self.original_reach)
        self.assertIn("positions", report)
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("live_execution_allowed", True))
        # Confirm GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
