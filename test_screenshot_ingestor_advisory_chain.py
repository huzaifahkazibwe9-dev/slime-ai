#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for screenshot_ingestor.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest
from PIL import Image

from screenshot_ingestor import classify_rgb, median_rgb, extract_board
from occupancy_mask import build_occupancy_mask
import main


class ScreenshotIngestorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.occupancy_board = [["red", None], [None, "blue"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        # Tiny in-memory image for median_rgb
        self.tiny_img = Image.new("RGB", (5, 5), color=(100, 150, 200))

    def test_synthetic_screenshot_ingestor_advisory_chain(self):
        """Extend synthetic offline pipeline with screenshot_ingestor.classify_rgb
        and median_rgb chained to occupancy_mask on pure in-memory synthetic data.
        Confirms colour classification and median sampling succeed on valid inputs,
        fail-closed TypeError/ValueError on malformed inputs, inputs not mutated,
        occupancy provisional, and no gameplay flags claimed.
        No private fixtures. Offline/advisory only.
        """
        # Successful classify_rgb
        label = classify_rgb((255, 0, 0))
        self.assertIsInstance(label, str)
        self.assertEqual(label, "red")
        label2 = classify_rgb([0, 255, 0])
        self.assertEqual(label2, "green")

        # Successful median_rgb on in-memory image
        med = median_rgb(self.tiny_img, 2, 2)
        self.assertIsInstance(med, (list, tuple))
        self.assertEqual(len(med), 3)
        self.assertTrue(all(isinstance(c, (int, float)) for c in med))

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

        # Fail-closed on classify_rgb
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            classify_rgb("not a sequence")
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            classify_rgb((255, 0))  # wrong length
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            classify_rgb((True, 0, 0))  # bool channel
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            classify_rgb((float("nan"), 0, 0))  # non-finite

        # Fail-closed on median_rgb
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            median_rgb("not an image", 2, 2)
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            median_rgb(self.tiny_img, True, 2)
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            median_rgb(self.tiny_img, 0, 2)  # too close to edge
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            median_rgb(self.tiny_img, 10, 2)  # out of bounds

        # Fail-closed on extract_board (no filesystem success path required)
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            extract_board(123, {"grid_size": [2, 2], "bounds": [0, 0, 10, 10]})
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            extract_board("dummy.png", "not a dict")
        with self.assertRaises((TypeError, ValueError, FileNotFoundError)):
            extract_board("dummy.png", {"grid_size": "bad", "bounds": [0, 0, 1, 1]})


if __name__ == "__main__":
    unittest.main()
