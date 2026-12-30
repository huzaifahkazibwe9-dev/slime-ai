#!/usr/bin/env python3
"""Unit tests for color_components.find_components_report.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, structural results on synthetic boards, and no
mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from color_components import find_components_report


class ColorComponentsReportTests(unittest.TestCase):
    def setUp(self):
        self.valid_board = [
            ["red", "red", "blue"],
            ["red", "green", "blue"],
            ["green", "green", "blue"],
        ]

    def test_valid_find_components_report(self):
        board = copy.deepcopy(self.valid_board)
        report = find_components_report(board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("red", report["result"])
        self.assertEqual(len(report["result"]["red"]), 1)
        self.assertEqual(report["result"]["red"][0]["size"], 3)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation of original
        self.assertEqual(board, self.valid_board)

    def test_type_error_non_list_board(self):
        report = find_components_report("not a board")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_non_rectangular(self):
        bad = [["red", "blue"], ["red"]]
        report = find_components_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("rectangular", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_non_string_colour(self):
        bad = [["red", 123]]
        report = find_components_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_empty_colour(self):
        bad = [["red", "   "]]
        report = find_components_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_board_returns_empty(self):
        # Empty board is valid and returns empty dict
        report = find_components_report([])
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], {})
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_safety_flags_always_present(self):
        report = find_components_report(self.valid_board)
        for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
            self.assertIn(key, report)
            self.assertFalse(report[key])


if __name__ == "__main__":
    unittest.main()
