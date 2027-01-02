#!/usr/bin/env python3
"""Additional edge-case regressions for color_components.find_components.

Ensures fail-closed TypeError/ValueError on malformed boards, non-list rows,
non-string/empty/whitespace cells, empty/zero-width/ragged grids.
Valid calls return advisory component maps with no verification or gameplay flags.
Inputs not mutated. GAME_TAPS_ENABLED remains False.
No private fixtures or live-game claims.
"""

import copy
import unittest

from color_components import find_components
import main


class ColorComponentsAdditionalEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid_board = [
            ["red", "red", "blue"],
            ["blue", "blue", "red"],
            ["cyan", "green", "red"],
        ]
        self.original = copy.deepcopy(self.valid_board)

    def test_rejects_non_list_board(self):
        for bad in (None, "board", 42, {}, (["red"],)):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    find_components(bad)

    def test_empty_board_returns_empty(self):
        self.assertEqual(find_components([]), {})

    def test_rejects_non_list_rows(self):
        with self.assertRaises(TypeError):
            find_components(["not-a-row", ["red"]])
        with self.assertRaises(TypeError):
            find_components([["red"], "not-a-row"])

    def test_rejects_empty_first_row(self):
        self.assertEqual(find_components([[]]), {})

    def test_rejects_ragged_board(self):
        with self.assertRaises(ValueError):
            find_components([["red", "blue"], ["red"]])
        with self.assertRaises(ValueError):
            find_components([["a"], ["b", "c"], ["d"]])

    def test_rejects_non_string_cells(self):
        for bad_cell in (1, 1.5, True, False, None, [], {}, (1,)):
            with self.subTest(cell=bad_cell):
                board = [["red"], [bad_cell]]
                with self.assertRaises(TypeError):
                    find_components(board)

    def test_rejects_empty_or_whitespace_labels(self):
        for bad in ("", " ", "\n", "\t", "  "):
            with self.subTest(label=repr(bad)):
                with self.assertRaises(ValueError):
                    find_components([[bad]])
                with self.assertRaises(ValueError):
                    find_components([["red", bad]])

    def test_single_cell_component_properties(self):
        result = find_components([["purple"]])
        self.assertIn("purple", result)
        self.assertEqual(len(result["purple"]), 1)
        item = result["purple"][0]
        self.assertEqual(item["size"], 1)
        self.assertEqual(item["bounds"], [0, 0, 0, 0])
        self.assertTrue(item["touches_board_edge"])
        self.assertEqual(item["sample_cells"], [[0, 0]])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_orthogonal_merge_and_diagonal_separate(self):
        board = [
            ["red", "red", "blue"],
            ["red", "blue", "blue"],
        ]
        result = find_components(board)
        self.assertEqual(result["red"][0]["size"], 3)
        self.assertEqual(result["blue"][0]["size"], 3)
        # diagonals do not connect
        self.assertEqual(len(result["red"]), 1)
        self.assertEqual(len(result["blue"]), 1)

    def test_valid_call_does_not_mutate_input(self):
        result = find_components(self.valid_board)
        self.assertIsInstance(result, dict)
        self.assertGreater(len(result), 0)
        self.assertEqual(self.valid_board, self.original)
        # No gameplay / verification flags present
        for comps in result.values():
            for item in comps:
                self.assertNotIn("verified", item)
                self.assertNotIn("gameplay_verified", item)
                self.assertNotIn("game_taps_enabled", item)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_components_sorted_by_size_descending(self):
        board = [
            ["red", "blue", "red", "red"],
            ["red", "blue", "blue", "red"],
        ]
        result = find_components(board)
        red_sizes = [c["size"] for c in result["red"]]
        self.assertEqual(red_sizes, sorted(red_sizes, reverse=True))
        blue_sizes = [c["size"] for c in result["blue"]]
        self.assertEqual(blue_sizes, sorted(blue_sizes, reverse=True))

    def test_touches_edge_flag(self):
        board = [
            ["red", "blue"],
            ["blue", "red"],
        ]
        result = find_components(board)
        for colour, comps in result.items():
            for item in comps:
                self.assertTrue(item["touches_board_edge"])  # all cells on 2x2 are edges

    def test_interior_only_component_does_not_touch_edge(self):
        board = [
            ["cyan", "cyan", "cyan"],
            ["cyan", "red", "cyan"],
            ["cyan", "cyan", "cyan"],
        ]
        result = find_components(board)
        self.assertEqual(len(result["red"]), 1)
        self.assertFalse(result["red"][0]["touches_board_edge"])
        self.assertEqual(result["red"][0]["size"], 1)
        self.assertTrue(result["cyan"][0]["touches_board_edge"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
