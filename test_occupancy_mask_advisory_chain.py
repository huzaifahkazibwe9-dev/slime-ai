#!/usr/bin/env python3
"""Additional synthetic offline advisory-chain regressions for occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps and does
not depend on private Level 39 fixtures. Confirms provisional occupancy and
that inputs are never mutated.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask, BACKGROUND
import main


class OccupancyMaskAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "cyan", None],
            ["green", "blue", "yellow"],
            [None, "green", "red"],
        ]
        self.original = copy.deepcopy(self.board)

    def test_valid_mask_advisory_and_no_mutation(self):
        result = build_occupancy_mask(self.board)
        self.assertEqual(result["height"], 3)
        self.assertEqual(result["width"], 3)
        self.assertEqual(result["mask"], [
            [1, 0, 0],
            [0, 1, 1],
            [0, 0, 1],
        ])
        self.assertEqual(result["foreground_total"], 4)
        self.assertEqual(result["foreground_counts"], {
            "red": 2,
            "blue": 1,
            "yellow": 1,
        })
        self.assertFalse(result["verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(result["background_candidates"], sorted(BACKGROUND))

        # Source board not mutated
        self.assertEqual(self.board, self.original)

        # Safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_additional_malformed_inputs(self):
        # Nested non-list
        with self.assertRaises(TypeError):
            build_occupancy_mask([["red"], "not-a-row"])
        # Cell that is a list
        with self.assertRaises(TypeError):
            build_occupancy_mask([[["nested"]]])
        # Cell that is a dict
        with self.assertRaises(TypeError):
            build_occupancy_mask([[{"colour": "red"}]])
        # Bool is not a valid colour (already type-checked, but explicit)
        with self.assertRaises(TypeError):
            build_occupancy_mask([[True, False]])
        # Float cell
        with self.assertRaises(TypeError):
            build_occupancy_mask([[1.5]])
        # Empty string already covered elsewhere; whitespace variants
        with self.assertRaises(ValueError):
            build_occupancy_mask([["\n"]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["red", " "]])

    def test_single_cell_and_all_none_edges(self):
        result = build_occupancy_mask([["purple"]])
        self.assertEqual(result["mask"], [[1]])
        self.assertEqual(result["foreground_total"], 1)
        self.assertFalse(result["verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])

        result_none = build_occupancy_mask([[None, None], [None, None]])
        self.assertEqual(result_none["mask"], [[0, 0], [0, 0]])
        self.assertEqual(result_none["foreground_total"], 0)
        self.assertFalse(result_none["verified"])
        self.assertFalse(result_none["gameplay_verified"])
        self.assertFalse(result_none["live_execution_allowed"])
        self.assertFalse(result_none["game_taps_enabled"])

        # No mutation on original from setUp
        self.assertEqual(self.board, self.original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_large_synthetic_board_provisional(self):
        # Pure synthetic large board (not Level 39)
        board = [["cyan"] * 10 for _ in range(10)]
        board[0][0] = "red"
        board[5][5] = "blue"
        original = copy.deepcopy(board)
        result = build_occupancy_mask(board)
        self.assertEqual(result["height"], 10)
        self.assertEqual(result["width"], 10)
        self.assertEqual(result["foreground_total"], 2)
        self.assertFalse(result["verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
