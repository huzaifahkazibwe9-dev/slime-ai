#!/usr/bin/env python3
"""Additional synthetic offline edge-case tests for occupancy_mask.build_occupancy_mask_report.

Extends coverage for boundary boards, whitespace handling, nested type errors,
large synthetic grids, and consistent fail-closed safety flags.
Offline/advisory only. No private fixtures. Never enables gameplay taps.
"""

import unittest
import copy

from occupancy_mask import build_occupancy_mask_report


class TestAdditionalOccupancyMaskReportEdges(unittest.TestCase):
    def _assert_safety(self, report):
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_single_cell_occupied(self):
        board = [["red"]]
        report = build_occupancy_mask_report(board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["height"], 1)
        self.assertEqual(report["result"]["width"], 1)
        self.assertEqual(report["result"]["foreground_total"], 1)
        self.assertEqual(report["result"]["mask"], [[1]])
        self.assertFalse(report["result"]["verified"])
        self._assert_safety(report)

    def test_single_cell_background(self):
        board = [["cyan"]]
        report = build_occupancy_mask_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["foreground_total"], 0)
        self.assertEqual(report["result"]["mask"], [[0]])
        self._assert_safety(report)

    def test_all_none_board(self):
        board = [[None, None], [None, None]]
        report = build_occupancy_mask_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["foreground_total"], 0)
        self.assertEqual(report["result"]["mask"], [[0, 0], [0, 0]])
        self._assert_safety(report)

    def test_whitespace_only_string_fails(self):
        for bad in ([[" "]], [["\t"]], [["\n"]], [["   "]], [["\r"]]):
            report = build_occupancy_mask_report(bad)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIsInstance(report["error"], str)
            self._assert_safety(report)

    def test_nested_non_list_row_type_error(self):
        report = build_occupancy_mask_report(["red"])  # row is not a list
        self.assertFalse(report["ok"])
        self.assertIn("lists", report["error"].lower())
        self._assert_safety(report)

    def test_large_synthetic_board_success(self):
        # 50x50 all "red" — pure synthetic, no fixtures
        board = [["red"] * 50 for _ in range(50)]
        original = copy.deepcopy(board)
        report = build_occupancy_mask_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["height"], 50)
        self.assertEqual(report["result"]["width"], 50)
        self.assertEqual(report["result"]["foreground_total"], 2500)
        self.assertEqual(board, original)  # no mutation
        self._assert_safety(report)
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["verified"])

    def test_mixed_background_and_foreground_counts(self):
        board = [
            ["red", "cyan", "green", "blue"],
            ["yellow", None, "cyan", "purple"],
        ]
        report = build_occupancy_mask_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["foreground_total"], 4)  # red, blue, yellow, purple
        counts = report["result"]["foreground_counts"]
        self.assertEqual(counts.get("red"), 1)
        self.assertEqual(counts.get("blue"), 1)
        self.assertNotIn("cyan", counts)
        self.assertNotIn("green", counts)
        self._assert_safety(report)

    def test_zero_width_row_fails(self):
        report = build_occupancy_mask_report([[]])
        self.assertFalse(report["ok"])
        self.assertIn("rectangular", report["error"].lower())
        self._assert_safety(report)


if __name__ == "__main__":
    unittest.main()
