#!/usr/bin/env python3
"""Additional synthetic offline edge-case tests for color_topology.analyze_board_report.

Extends coverage for single-cell, uniform, large synthetic grids, whitespace,
None/bool cells, zero-width, component counting, and consistent fail-closed
safety flags. Offline/advisory only. No private fixtures. Never enables
gameplay taps.
"""

import unittest
import copy

from color_topology import analyze_board_report


class TestAdditionalColorTopologyReportEdges(unittest.TestCase):
    def _assert_safety(self, report):
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_single_cell_success(self):
        board = [["red"]]
        original = copy.deepcopy(board)
        report = analyze_board_report(board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["grid_size"], [1, 1])
        self.assertEqual(report["result"]["total_cells"], 1)
        self.assertEqual(report["result"]["colour_counts"], {"red": 1})
        self.assertEqual(len(report["result"]["components"]), 1)
        self.assertEqual(report["result"]["components"][0]["size"], 1)
        self.assertTrue(report["result"]["components"][0]["edge_contact"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self._assert_safety(report)
        self.assertEqual(board, original)

    def test_uniform_color_one_component(self):
        board = [["blue"] * 4 for _ in range(3)]
        original = copy.deepcopy(board)
        report = analyze_board_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["grid_size"], [3, 4])
        self.assertEqual(report["result"]["total_cells"], 12)
        self.assertEqual(report["result"]["colour_counts"], {"blue": 12})
        self.assertEqual(len(report["result"]["components"]), 1)
        self.assertEqual(report["result"]["components"][0]["size"], 12)
        self.assertTrue(report["result"]["checks"]["all_cells_accounted_for"])
        self._assert_safety(report)
        self.assertEqual(board, original)

    def test_large_synthetic_board_no_mutation(self):
        size = 20
        board = [["green" if (r + c) % 2 == 0 else "yellow" for c in range(size)] for r in range(size)]
        original = copy.deepcopy(board)
        report = analyze_board_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["grid_size"], [size, size])
        self.assertEqual(report["result"]["total_cells"], size * size)
        self.assertGreater(len(report["result"]["components"]), 1)
        self.assertTrue(report["result"]["checks"]["all_cells_accounted_for"])
        self.assertTrue(report["result"]["checks"]["colour_counts_reconstructed"])
        self._assert_safety(report)
        self.assertEqual(board, original)

    def test_whitespace_only_cells_fail_closed(self):
        for bad in ([[" "]], [["\t"]], [["\n"]], [["\t\n "]]):
            report = analyze_board_report(bad)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("non-empty", report["error"].lower())
            self._assert_safety(report)

    def test_none_and_bool_cells_fail_closed(self):
        for bad in ([["red", None]], [[True]], [[False]], [["red", b"bytes"]]):
            report = analyze_board_report(bad)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("string", report["error"].lower())
            self._assert_safety(report)

    def test_zero_width_and_nested_non_list_fail_closed(self):
        report = analyze_board_report([[]])
        self.assertFalse(report["ok"])
        self.assertIn("rectangular", report["error"].lower())
        self._assert_safety(report)

        report = analyze_board_report([["red"], "not a list"])
        self.assertFalse(report["ok"])
        self.assertTrue("list" in report["error"].lower() or "rectangular" in report["error"].lower())
        self._assert_safety(report)

        report = analyze_board_report([None])
        self.assertFalse(report["ok"])
        self._assert_safety(report)

    def test_multiple_components_and_determinism(self):
        board = [
            ["red", "blue", "red"],
            ["blue", "blue", "green"],
            ["red", "green", "green"],
        ]
        r1 = analyze_board_report(board)
        r2 = analyze_board_report(copy.deepcopy(board))
        self.assertTrue(r1["ok"])
        self.assertEqual(r1["result"]["colour_counts"], r2["result"]["colour_counts"])
        self.assertEqual(len(r1["result"]["components"]), len(r2["result"]["components"]))
        self.assertTrue(r1["result"]["checks"]["all_cells_accounted_for"])
        self._assert_safety(r1)
        self._assert_safety(r2)

    def test_empty_string_and_padded_fail_closed(self):
        report = analyze_board_report([[""]])
        self.assertFalse(report["ok"])
        self.assertIn("non-empty", report["error"].lower())
        self._assert_safety(report)

        report = analyze_board_report([[" red "]])
        # " red " has strip() non-empty, so should succeed
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["colour_counts"], {" red ": 1})
        self._assert_safety(report)


if __name__ == "__main__":
    unittest.main()
