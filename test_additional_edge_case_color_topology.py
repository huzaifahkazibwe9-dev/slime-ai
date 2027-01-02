#!/usr/bin/env python3
"""Additional edge-case regressions for color_topology.analyze_board.

Covers non-list board (TypeError), empty board (ValueError), non-list rows
(TypeError), empty rows / non-rectangular boards (ValueError), non-string /
bool colour labels (TypeError), empty/whitespace labels (ValueError).
Pure synthetic advisory path confirms inputs unmutated, gameplay_verified=False,
pixel_removal_verified=False, game_taps_enabled=False, and GAME_TAPS_ENABLED
remains False. Offline/advisory only. No private fixtures or live data.
"""

import copy
import unittest

import main
from color_topology import analyze_board


class AdditionalColorTopologyEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid_board = [["red", "red"], ["blue", "blue"]]

    def test_non_list_board_raises_type_error(self):
        for bad in (None, 42, {}, "str", (["red"],)):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    analyze_board(bad)

    def test_empty_board_raises_value_error(self):
        with self.assertRaises(ValueError):
            analyze_board([])

    def test_non_list_first_row_raises_type_error(self):
        with self.assertRaises(TypeError):
            analyze_board(["not-a-list", ["red"]])

    def test_non_list_subsequent_row_raises_value_error(self):
        # Rectangular check raises ValueError before later per-row TypeError.
        with self.assertRaises(ValueError):
            analyze_board([["red"], "not-a-list"])

    def test_empty_row_raises_value_error(self):
        with self.assertRaises(ValueError):
            analyze_board([[]])

    def test_non_rectangular_board_raises_value_error(self):
        with self.assertRaises(ValueError):
            analyze_board([["red", "red"], ["blue"]])

    def test_non_string_colour_raises_type_error(self):
        for bad in (42, True, [], {}, None):
            with self.subTest(bad=type(bad).__name__):
                board = [["red"], [bad]]
                with self.assertRaises(TypeError):
                    analyze_board(board)

    def test_empty_or_whitespace_label_raises_value_error(self):
        for bad in ("", "   ", "\t"):
            with self.subTest(label=repr(bad)):
                board = [["red"], [bad]]
                with self.assertRaises(ValueError):
                    analyze_board(board)

    def test_valid_synthetic_path_is_advisory_and_unmutated(self):
        board = copy.deepcopy(self.valid_board)
        original = copy.deepcopy(board)
        report = analyze_board(board)
        self.assertEqual(board, original)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["pixel_removal_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertGreater(report["components"][0]["size"], 0)
        self.assertTrue(report["checks"]["all_cells_accounted_for"])
        self.assertTrue(report["checks"]["colour_counts_reconstructed"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_single_cell_is_accepted_as_advisory(self):
        board = [["cyan"]]
        report = analyze_board(board)
        self.assertEqual(report["total_cells"], 1)
        self.assertEqual(report["component_counts"], {"cyan": 1})
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["pixel_removal_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
