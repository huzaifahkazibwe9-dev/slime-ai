#!/usr/bin/env python3
"""Unit tests for color_topology.analyze_board_report.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, structural results on synthetic boards, and no
mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from color_topology import analyze_board_report


class ColorTopologyReportTests(unittest.TestCase):
    def setUp(self):
        self.valid_board = [
            ["red", "red", "blue"],
            ["red", "green", "blue"],
            ["green", "green", "blue"],
        ]

    def test_valid_analyze_board_report(self):
        board = copy.deepcopy(self.valid_board)
        report = analyze_board_report(board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["grid_size"], [3, 3])
        self.assertEqual(report["result"]["total_cells"], 9)
        self.assertIn("components", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation of original
        self.assertEqual(board, self.valid_board)

    def test_type_error_non_list_board(self):
        report = analyze_board_report("not a board")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_empty_board(self):
        report = analyze_board_report([])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_non_rectangular(self):
        bad = [["red", "blue"], ["red"]]
        report = analyze_board_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("rectangular", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_non_string_colour(self):
        bad = [["red", 123]]
        report = analyze_board_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_safety_flags_always_present(self):
        report = analyze_board_report(self.valid_board)
        for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
            self.assertIn(key, report)
            self.assertFalse(report[key])


if __name__ == "__main__":
    unittest.main()
