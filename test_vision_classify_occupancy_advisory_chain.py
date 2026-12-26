#!/usr/bin/env python3
"""Synthetic vision.classify_rgb → occupancy_mask advisory chain.

Pure in-memory RGB triples are classified, assembled into a board, and
passed to build_occupancy_mask. Confirms classification remains a plain
string, occupancy is provisional (verified=False), inputs are not mutated,
and no gameplay verification or taps are claimed or enabled.
GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.
"""
import copy
import unittest

from occupancy_mask import build_occupancy_mask
from vision import classify_rgb
import main


class VisionClassifyOccupancyAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_classify_to_occupancy_keeps_advisory(self):
        # Pure synthetic RGB samples covering several classes
        samples = [
            (255, 0, 0),    # red
            (0, 255, 0),    # green (background)
            (0, 0, 255),    # blue
            (255, 255, 255),# white
            (0, 0, 0),      # dark
            (200, 200, 200),# white-ish
        ]
        labels = [classify_rgb(rgb) for rgb in samples]
        self.assertEqual(labels[0], "red")
        self.assertEqual(labels[1], "green")
        self.assertEqual(labels[2], "blue")
        self.assertIn(labels[3], ("white", "gray"))
        self.assertEqual(labels[4], "dark")

        # Build a small rectangular board from labels
        board = [
            [labels[0], labels[1], None],
            [labels[2], labels[4], labels[5]],
        ]
        board_copy = copy.deepcopy(board)

        result = build_occupancy_mask(board)

        # Occupancy is always provisional
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("verified"))
        self.assertIn("mask", result)
        self.assertEqual(result["height"], 2)
        self.assertEqual(result["width"], 3)
        # green is background → unoccupied; red/blue/dark/white occupied
        self.assertEqual(result["foreground_total"], 4)
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("game_taps_enabled", False))

        # Source board not mutated
        self.assertEqual(board, board_copy)

        # No verification flags on the plain labels
        for label in labels:
            self.assertIsInstance(label, str)
            self.assertFalse(hasattr(label, "gameplay_verified"))

    def test_fail_closed_on_malformed_board_from_classify(self):
        # Even if classify succeeds, bad board shape fails closed
        with self.assertRaises(TypeError):
            build_occupancy_mask(None)
        with self.assertRaises(ValueError):
            build_occupancy_mask([])
        with self.assertRaises(TypeError):
            build_occupancy_mask([["red", 1]])  # non-string cell

    def test_main_taps_still_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(main, "GAMEPLAY_VERIFIED", False))


if __name__ == "__main__":
    unittest.main()
