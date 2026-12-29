#!/usr/bin/env python3
"""Unit tests for region_lane_mapper.map_lane_regions_report.

Fail-closed TypeError/ValueError on malformed inputs surface as ok=False.
Valid synthetic board/graph/reachability return ok=True with result, no input mutation,
and explicit safety flags (game_taps_enabled=False, etc.).
GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import copy
import unittest

from region_graph import build_region_graph
from region_lane_mapper import map_lane_regions_report


def _minimal_reachability(h=2, w=2):
    return {
        "results": [
            {
                "position_id": "test_pos",
                "direction": "up",
                "first_cell": [0, 0],
                "observed_colour": "red",
                "observed_ammo": 1,
                "identity_verified": False,
                "scenarios": [
                    {
                        "target_colour": "red",
                        "status": "REACHABLE",
                        "exposed_matching_cells": [{"row": 0, "column": 0, "colour": "red"}],
                        "matching_tiles_behind_blocker": [],
                        "lane_cells": [{"row": 0, "column": 0, "colour": "red"}],
                        "first_blocker": None,
                    }
                ],
            }
        ]
    }


class MapLaneRegionsReportTests(unittest.TestCase):
    def test_valid_inputs_ok_true_with_flags(self):
        board = [["red", "blue"], ["green", "yellow"]]
        graph = build_region_graph(board)
        reach = _minimal_reachability()
        board_copy = copy.deepcopy(board)
        graph_copy = copy.deepcopy(graph)
        reach_copy = copy.deepcopy(reach)

        report = map_lane_regions_report(board, graph, reach)

        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["grid_size"], [2, 2])
        self.assertGreaterEqual(report["result"]["mapped_positions"], 1)
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["live_execution_allowed"])
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation
        self.assertEqual(board, board_copy)
        self.assertEqual(graph, graph_copy)
        self.assertEqual(reach, reach_copy)

    def test_non_list_board_ok_false(self):
        graph = {"cell_region_ids": [["a"]], "region_count": 1}
        reach = _minimal_reachability()
        for bad in (None, {}, "board", 1, True):
            with self.subTest(bad=bad):
                report = map_lane_regions_report(bad, graph, reach)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertIn("must be a list", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_non_dict_graph_ok_false(self):
        board = [["red"]]
        reach = _minimal_reachability()
        for bad in (None, [], "graph", 1):
            with self.subTest(bad=bad):
                report = map_lane_regions_report(board, bad, reach)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertIn("must be a dict", report["error"])
                self.assertFalse(report["game_taps_enabled"])

    def test_non_dict_reachability_ok_false(self):
        board = [["red"]]
        graph = build_region_graph(board)
        for bad in (None, [], "reach", 1):
            with self.subTest(bad=bad):
                report = map_lane_regions_report(board, graph, bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertIn("must be a dict", report["error"])
                self.assertFalse(report["game_taps_enabled"])

    def test_empty_board_ok_false(self):
        report = map_lane_regions_report([], {"cell_region_ids": []}, {"results": []})
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_invalid_region_grid_ok_false(self):
        board = [["red", "blue"]]
        graph = {"cell_region_ids": [["a"]], "region_count": 1}  # wrong dimensions
        reach = {"results": []}
        report = map_lane_regions_report(board, graph, reach)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertIn("Region coordinate grid", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_always_present(self):
        board = [["red"]]
        graph = build_region_graph(board)
        reach = {"results": []}
        for b, g, r in (
            (board, graph, reach),
            (None, graph, reach),
            (board, None, reach),
            (board, graph, None),
        ):
            report = map_lane_regions_report(b, g, r)
            self.assertIn("ok", report)
            self.assertIn("result", report)
            self.assertIn("error", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
