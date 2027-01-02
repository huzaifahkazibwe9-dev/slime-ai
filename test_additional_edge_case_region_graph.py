#!/usr/bin/env python3
"""Additional edge-case regressions for region_graph.build_region_graph.

Covers non-list board (TypeError), empty board (ValueError), non-list rows
(TypeError), empty rows (ValueError), non-rectangular boards (ValueError),
non-string / bool colour labels (TypeError), empty/whitespace labels
(ValueError), pure synthetic advisory path (inputs not mutated,
game_taps_enabled=False / gameplay_verified=False, GAME_TAPS_ENABLED remains
False). Offline/advisory only. No private fixtures or live data.
"""

import copy
import unittest

import main
from region_graph import build_region_graph


class AdditionalRegionGraphEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid_board = [["red", "red"], [None, "blue"]]

    def test_non_list_board_raises_type_error(self):
        for bad in (None, 42, {}, "str", (["red"],)):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    build_region_graph(bad)

    def test_empty_board_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_region_graph([])

    def test_non_list_row_raises_type_error(self):
        with self.assertRaises(TypeError):
            build_region_graph([["red"], "not-a-list"])

    def test_empty_row_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_region_graph([[]])

    def test_non_rectangular_board_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_region_graph([["red", "red"], ["blue"]])

    def test_non_string_colour_raises_type_error(self):
        for bad in (42, True, [], {}):
            with self.subTest(bad=type(bad).__name__):
                board = [["red"], [bad]]
                with self.assertRaises(TypeError):
                    build_region_graph(board)

    def test_empty_or_whitespace_label_raises_value_error(self):
        for bad in ("", "   ", "\t"):
            with self.subTest(label=repr(bad)):
                board = [["red"], [bad]]
                with self.assertRaises(ValueError):
                    build_region_graph(board)

    def test_valid_synthetic_path_is_advisory_and_unmutated(self):
        board = copy.deepcopy(self.valid_board)
        original = copy.deepcopy(board)
        report = build_region_graph(board)
        self.assertEqual(board, original)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertGreater(report["region_count"], 0)
        self.assertTrue(report["checks"]["all_occupied_cells_assigned"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_all_none_board_is_accepted_as_advisory(self):
        board = [[None, None], [None, None]]
        report = build_region_graph(board)
        self.assertEqual(report["region_count"], 0)
        self.assertEqual(report["occupied_cells"], 0)
        self.assertEqual(report["empty_cells"], 4)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
