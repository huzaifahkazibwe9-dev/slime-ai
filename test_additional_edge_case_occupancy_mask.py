#!/usr/bin/env python3
"""Additional edge-case regressions for occupancy_mask.build_occupancy_mask.

Pure offline synthetic tests. No private fixtures, no gameplay taps, no claims of verification.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask, BACKGROUND
import main


class AdditionalOccupancyMaskEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "cyan", None],
            ["green", "blue", "yellow"],
        ]
        self.board_orig = copy.deepcopy(self.board)

    def test_valid_mask_is_provisional_and_advisory(self):
        result = build_occupancy_mask(self.board)
        self.assertEqual(result["height"], 2)
        self.assertEqual(result["width"], 3)
        self.assertEqual(result["mask"], [
            [1, 0, 0],
            [0, 1, 1],
        ])
        self.assertEqual(result["foreground_counts"], {
            "red": 1,
            "blue": 1,
            "yellow": 1,
        })
        self.assertEqual(result["foreground_total"], 3)
        self.assertEqual(result["background_candidates"], sorted(BACKGROUND))
        # Occupancy is always provisional.
        # Inputs not mutated
        self.assertEqual(self.board, self.board_orig)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_non_list_rows(self):
        with self.assertRaises(TypeError):
            build_occupancy_mask([["red", "blue"], "not-a-row"])
        with self.assertRaises(TypeError):
            build_occupancy_mask([("red", "blue")])
        with self.assertRaises(TypeError):
            build_occupancy_mask([{"a": 1}])
        # Inputs not mutated on reject path
        board = [["red"], "bad"]
        board_orig = copy.deepcopy(board)
        with self.assertRaises(TypeError):
            build_occupancy_mask(board)
        self.assertEqual(board, board_orig)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_nested_or_container_cells(self):
        with self.assertRaises(TypeError):
            build_occupancy_mask([[["red"]]])
        with self.assertRaises(TypeError):
            build_occupancy_mask([[{"colour": "red"}]])
        with self.assertRaises(TypeError):
            build_occupancy_mask([[{"red"}]])
        with self.assertRaises(TypeError):
            build_occupancy_mask([[("red",)]])

    def test_rejects_bool_and_float_cells(self):
        with self.assertRaises(TypeError):
            build_occupancy_mask([[True]])
        with self.assertRaises(TypeError):
            build_occupancy_mask([[False]])
        with self.assertRaises(TypeError):
            build_occupancy_mask([[1.5]])
        with self.assertRaises(TypeError):
            build_occupancy_mask([[0]])

    def test_rejects_empty_board_and_zero_width(self):
        with self.assertRaises(ValueError):
            build_occupancy_mask([])
        with self.assertRaises(ValueError):
            build_occupancy_mask([[]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([[], []])

    def test_rejects_ragged_board(self):
        with self.assertRaises(ValueError):
            build_occupancy_mask([["red", "blue"], ["cyan"]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["a"], ["b", "c"], ["d"]])

    def test_rejects_whitespace_and_empty_labels(self):
        with self.assertRaises(ValueError):
            build_occupancy_mask([[""]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([[" "]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["\n"]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["red", "\t"]])

    def test_none_and_background_are_unoccupied(self):
        board = [
            [None, "cyan", "green"],
            ["cyan", None, "green"],
        ]
        board_orig = copy.deepcopy(board)
        result = build_occupancy_mask(board)
        self.assertEqual(result["mask"], [
            [0, 0, 0],
            [0, 0, 0],
        ])
        self.assertEqual(result["foreground_total"], 0)
        self.assertEqual(result["foreground_counts"], {})
        self.assertFalse(result["verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(board, board_orig)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_single_cell_foreground(self):
        result = build_occupancy_mask([["purple"]])
        self.assertEqual(result["width"], 1)
        self.assertEqual(result["height"], 1)
        self.assertEqual(result["mask"], [[1]])
        self.assertEqual(result["foreground_counts"], {"purple": 1})
        self.assertEqual(result["foreground_total"], 1)
        self.assertFalse(result["verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_no_gameplay_flags_and_taps_disabled(self):
        result = build_occupancy_mask([["red", "blue"], ["cyan", None]])
        self.assertFalse(result["verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertNotIn(True, [
            result.get("game_taps_enabled", False),
            result.get("gameplay_verified", False),
            result.get("live_execution_allowed", False),
        ])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main(verbosity=2)
