#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → persistent_transition.persistent_transition → region_detector.find_connected_regions.

Extends the longest pure in-memory advisory chain with connected-region detection
on a synthetic incomplete board. Confirms structural results only (regions list
with colour/size/bbox; no verification flags), source board unchanged, no mutation
of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from region_detector import find_connected_regions
import main


class LongestAdvisoryChainWithRegionDetectorTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_region_detector(self):
        board = [
            ["red", "red", "cyan", "cyan"],
            ["cyan", "red", "cyan", "blue"],
            ["cyan", "cyan", "blue", "blue"],
        ]
        original_board = copy.deepcopy(board)

        regions = find_connected_regions(board)
        self.assertIsInstance(regions, list)
        self.assertGreaterEqual(len(regions), 1)
        for r in regions:
            self.assertIn("colour", r)
            self.assertIn("size", r)
            self.assertIn("top", r)
            self.assertIn("bottom", r)
            self.assertIn("left", r)
            self.assertIn("right", r)
            self.assertGreater(r["size"], 0)
            self.assertFalse(r.get("verified", False))  # no verification claimed

        # Source data unchanged
        self.assertEqual(board, original_board)

        # Fail-closed on malformed inputs
        with self.assertRaises(TypeError):
            find_connected_regions(None)
        with self.assertRaises(TypeError):
            find_connected_regions("not a board")
        with self.assertRaises(ValueError):
            find_connected_regions([[]])  # empty rows
        with self.assertRaises(TypeError):
            find_connected_regions([[1, 2], [3, 4]])  # non-string cells? wait, actually strings or None expected, but TypeError on background or structure

        # Background type check
        with self.assertRaises(TypeError):
            find_connected_regions(board, background=123)

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_empty_and_single_cell_boards(self):
        empty_regions = find_connected_regions([["cyan", "cyan"], ["cyan", "cyan"]])
        self.assertEqual(empty_regions, [])

        single = find_connected_regions([["green"]])
        self.assertEqual(len(single), 1)
        self.assertEqual(single[0]["colour"], "green")
        self.assertEqual(single[0]["size"], 1)


if __name__ == "__main__":
    unittest.main()
