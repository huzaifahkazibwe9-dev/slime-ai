#!/usr/bin/env python3
"""Additional edge-case regressions for edge_confidence.analyze_board.

Pure offline synthetic tests. No private fixtures, no gameplay taps, no claims of verification.
"""

import copy
import unittest

from edge_confidence import analyze_board
import main


class AdditionalEdgeConfidenceEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "blue", "cyan"],
            ["green", "yellow", "red"],
            ["blue", "cyan", "green"],
        ]
        self.board_orig = copy.deepcopy(self.board)

    def test_valid_synthetic_analysis_advisory(self):
        result = analyze_board(self.board)
        self.assertEqual(result["grid_size"][0], 3)
        self.assertEqual(result["grid_size"][1], 3)
        self.assertGreater(result["boundary_cells"], 0)
        self.assertGreater(result["interior_cells"], 0)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        # Inputs not mutated
        self.assertEqual(self.board, self.board_orig)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_non_list_board(self):
        with self.assertRaises(TypeError):
            analyze_board(None)
        with self.assertRaises(TypeError):
            analyze_board("board")
        with self.assertRaises(TypeError):
            analyze_board({})

    def test_rejects_empty_or_zero_width(self):
        with self.assertRaises(ValueError):
            analyze_board([])
        with self.assertRaises(ValueError):
            analyze_board([[]])
        with self.assertRaises(ValueError):
            analyze_board([["a"], []])

    def test_rejects_non_list_rows(self):
        with self.assertRaises(TypeError):
            analyze_board([["red"], "not-row"])
        with self.assertRaises(TypeError):
            analyze_board([None])

    def test_rejects_non_string_cells(self):
        with self.assertRaises(TypeError):
            analyze_board([[1]])
        with self.assertRaises(TypeError):
            analyze_board([[True]])
        with self.assertRaises(TypeError):
            analyze_board([[None]])
        with self.assertRaises(TypeError):
            analyze_board([[3.14]])

    def test_rejects_empty_or_whitespace_labels(self):
        with self.assertRaises(ValueError):
            analyze_board([[""]])
        with self.assertRaises(ValueError):
            analyze_board([["   "]])
        with self.assertRaises(ValueError):
            analyze_board([["\t\n"]])

    def test_rejects_ragged_boards(self):
        with self.assertRaises(ValueError):
            analyze_board([["a", "b"], ["c"]])
        with self.assertRaises(ValueError):
            analyze_board([["a"], ["b", "c"]])

    def test_boundary_and_interior_classification(self):
        board = [["a", "b"], ["c", "d"]]
        result = analyze_board(board)
        # All are boundary on 2x2
        self.assertEqual(result["boundary_cells"], 4)
        self.assertEqual(result["interior_cells"], 0)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_no_gameplay_flags_and_taps_disabled(self):
        result = analyze_board([["red"]])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
