#!/usr/bin/env python3
"""Additional edge-case regressions for region_detector.find_connected_regions.

Ensures fail-closed TypeError/ValueError on malformed boards, non-string background,
bool/non-string cells, and empty/whitespace cells. Remains pure advisory.
No private fixtures. GAME_TAPS_ENABLED stays False. Inputs not mutated.
"""

import copy
import unittest

from region_detector import find_connected_regions
import main


class RegionDetectorAdditionalEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid_board = [
            ["red", "red", "cyan"],
            ["cyan", "blue", "blue"],
            ["green", None, "red"],
        ]
        self.original = copy.deepcopy(self.valid_board)

    def test_rejects_non_list_board(self):
        for bad in (None, "board", 42, {}, (["red"],)):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    find_connected_regions(bad)

    def test_rejects_empty_board(self):
        with self.assertRaises(TypeError):
            find_connected_regions([])

    def test_rejects_non_list_rows(self):
        with self.assertRaises(TypeError):
            find_connected_regions(["not-a-row", ["red"]])

    def test_rejects_non_rectangular(self):
        ragged = [["red", "blue"], ["red"]]
        with self.assertRaises(ValueError):
            find_connected_regions(ragged)

    def test_rejects_zero_width(self):
        with self.assertRaises(ValueError):
            find_connected_regions([[]])

    def test_rejects_non_string_cells(self):
        for bad_cell in (True, 42, 3.14, [], {}):
            with self.subTest(cell=type(bad_cell).__name__):
                board = [["red", bad_cell]]
                with self.assertRaises(TypeError):
                    find_connected_regions(board)

    def test_rejects_non_string_background(self):
        for bad_bg in (None, 42, True, [], {}):
            with self.subTest(bg=type(bad_bg).__name__):
                with self.assertRaises(TypeError):
                    find_connected_regions(self.valid_board, background=bad_bg)

    def test_empty_and_whitespace_cells_treated_as_background(self):
        board = [["red", "", "  "], ["red", None, "blue"]]
        regions = find_connected_regions(board)
        colours = sorted(r["colour"] for r in regions)
        self.assertEqual(colours, ["blue", "red"])
        self.assertEqual(self.valid_board, self.original)  # original not touched

    def test_valid_call_returns_advisory_regions(self):
        regions = find_connected_regions(self.valid_board)
        self.assertIsInstance(regions, list)
        self.assertGreater(len(regions), 0)
        for r in regions:
            self.assertIn("colour", r)
            self.assertIn("size", r)
            self.assertNotIn("verified", r)
            self.assertFalse(r.get("gameplay_verified"))
            self.assertFalse(r.get("game_taps_enabled"))
            self.assertFalse(r.get("live_execution_allowed"))
        # Board not mutated
        self.assertEqual(self.valid_board, self.original)
        # Global safety remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
