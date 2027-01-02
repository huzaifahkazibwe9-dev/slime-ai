#!/usr/bin/env python3
"""Unit tests for region_graph.build_region_graph_report.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, and no mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from region_graph import build_region_graph_report


class RegionGraphReportTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", "blue"],
            ["red", None, "blue"],
            ["green", "green", "blue"],
        ]

    def test_valid_report(self):
        report = build_region_graph_report(self.board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["region_count"], 3)
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_board_value_error(self):
        report = build_region_graph_report([])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_type_error_non_list(self):
        for bad in (None, "board", 42, {"a": 1}, True):
            report = build_region_graph_report(bad)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("list", report["error"].lower())
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_ragged_board_value_error(self):
        report = build_region_graph_report([["a", "b"], ["c"]])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("rectangular", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_non_string_colour_type_error(self):
        report = build_region_graph_report([[42]])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_no_mutation(self):
        original = copy.deepcopy(self.board)
        build_region_graph_report(self.board)
        self.assertEqual(self.board, original)

    def test_flags_always_present(self):
        for board in (self.board, [], "bad", [[None]]):
            report = build_region_graph_report(board)
            self.assertIn("ok", report)
            self.assertIn("result", report)
            self.assertIn("error", report)
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
