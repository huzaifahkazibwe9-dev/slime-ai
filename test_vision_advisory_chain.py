#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for vision.classify_rgb / median_rgb.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest
from PIL import Image

from vision import classify_rgb, median_rgb
from occupancy_mask import build_occupancy_mask
import main


class VisionAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.occupancy_board = [
            ["red", "blue"],
            ["green", "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        # Tiny synthetic image for median_rgb
        self.img = Image.new("RGB", (5, 5), color=(200, 50, 50))

    def test_valid_classify_and_median_advisory_chain(self):
        label = classify_rgb([200, 50, 50])
        self.assertIsInstance(label, str)
        self.assertTrue(label)

        med = median_rgb(self.img, 2, 2)
        self.assertIsInstance(med, tuple)
        self.assertEqual(len(med), 3)

        # Chain to occupancy_mask on independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 2)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises(TypeError):
            classify_rgb("red")
        with self.assertRaises(TypeError):
            classify_rgb(None)
        with self.assertRaises(ValueError):
            classify_rgb([255, 0])
        with self.assertRaises(TypeError):
            classify_rgb([True, 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([float("nan"), 0, 0])

        with self.assertRaises(TypeError):
            median_rgb("not-an-image", 2, 2)
        with self.assertRaises(TypeError):
            median_rgb(self.img, True, 2)
        with self.assertRaises(TypeError):
            median_rgb(self.img, 2, "y")
        with self.assertRaises(ValueError):
            median_rgb(self.img, 0, 2)
        with self.assertRaises(ValueError):
            median_rgb(self.img, 10, 2)


if __name__ == "__main__":
    unittest.main()
