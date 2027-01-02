"""Synthetic offline tests for provisional occupancy mask generation.

No private fixtures required. Verified flag always remains false.
"""

import unittest

from occupancy_mask import build_occupancy_mask, BACKGROUND


class OccupancyMaskTests(unittest.TestCase):
    def test_rejects_non_list_board(self):
        with self.assertRaises(TypeError):
            build_occupancy_mask("not-a-board")
        with self.assertRaises(TypeError):
            build_occupancy_mask(None)
        with self.assertRaises(TypeError):
            build_occupancy_mask(42)

    def test_rejects_non_rectangular_or_empty(self):
        with self.assertRaises(ValueError):
            build_occupancy_mask([])
        with self.assertRaises(ValueError):
            build_occupancy_mask([[]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["red"], ["red", "blue"]])

    def test_rejects_invalid_cell_types(self):
        with self.assertRaises(TypeError):
            build_occupancy_mask([["red", 1]])
        with self.assertRaises(TypeError):
            build_occupancy_mask([[True]])

    def test_rejects_empty_or_whitespace_colour_labels(self):
        with self.assertRaises(ValueError):
            build_occupancy_mask([[""]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["   "]])
        with self.assertRaises(ValueError):
            build_occupancy_mask([["red", "\t"]])

    def test_synthetic_mask_background_and_counts(self):
        board = [
            ["red", "cyan", "green"],
            [None, "blue", "red"],
            ["green", "yellow", "cyan"],
        ]
        result = build_occupancy_mask(board)
        self.assertEqual(result["height"], 3)
        self.assertEqual(result["width"], 3)
        self.assertEqual(result["mask"], [
            [1, 0, 0],
            [0, 1, 1],
            [0, 1, 0],
        ])
        self.assertEqual(result["foreground_counts"], {
            "red": 2,
            "blue": 1,
            "yellow": 1,
        })
        self.assertEqual(result["foreground_total"], 4)
        self.assertEqual(result["background_candidates"], sorted(BACKGROUND))
        self.assertFalse(result["verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])

    def test_all_background_is_empty(self):
        board = [["cyan", "green"], ["green", "cyan"]]
        result = build_occupancy_mask(board)
        self.assertEqual(result["foreground_total"], 0)
        self.assertEqual(result["mask"], [[0, 0], [0, 0]])
        self.assertFalse(result["verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
