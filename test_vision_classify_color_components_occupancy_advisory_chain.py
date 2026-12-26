#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression:
vision.classify_rgb → color_components.find_components → occupancy_mask.

Pure in-memory RGB classification assembled into a board, connected components
found (structural only), then provisional occupancy mask built.
Confirms no mutation, fail-closed on malformed inputs, GAME_TAPS_ENABLED remains False.
No private fixtures or fabricated evidence. Offline/advisory only.
"""

import copy
import unittest

from vision import classify_rgb
from color_components import find_components
from occupancy_mask import build_occupancy_mask
import main


class VisionClassifyColorComponentsOccupancyAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_produces_advisory_components_and_occupancy(self):
        # Pure synthetic RGB samples.
        samples = [
            (255, 0, 0),    # red
            (255, 0, 0),    # red (adjacent)
            (0, 255, 0),    # green (background)
            (0, 0, 255),    # blue
        ]
        labels = [classify_rgb(rgb) for rgb in samples]
        self.assertEqual(labels, ["red", "red", "green", "blue"])

        # Assemble 2x2 board.
        board = [
            [labels[0], labels[1]],
            [labels[2], labels[3]],
        ]
        original_board = copy.deepcopy(board)

        components = find_components(board)
        self.assertIsInstance(components, dict)
        self.assertIn("red", components)
        self.assertEqual(len(components["red"]), 1)
        self.assertEqual(components["red"][0]["size"], 2)
        self.assertIn("blue", components)
        self.assertEqual(components["blue"][0]["size"], 1)
        self.assertIn("green", components)
        self.assertEqual(components["green"][0]["size"], 1)
        # Structural only; no gameplay verification claimed by components
        self.assertNotIn("gameplay_verified", components)
        self.assertNotIn("game_taps_enabled", components)
        self.assertEqual(board, original_board)  # not mutated

        occupancy = build_occupancy_mask(board)
        self.assertEqual(occupancy["verified"], False)
        # green is background; red/blue are foreground
        self.assertEqual(occupancy["foreground_total"], 3)
        self.assertIn("red", occupancy["foreground_counts"])
        self.assertIn("blue", occupancy["foreground_counts"])
        self.assertNotIn("green", occupancy["foreground_counts"])
        self.assertEqual(board, original_board)  # still not mutated

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            find_components(None)
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red"], "not-a-list"])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb([1, 2])  # wrong length

    def test_main_taps_still_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
