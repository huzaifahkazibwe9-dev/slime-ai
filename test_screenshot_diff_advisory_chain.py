#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for screenshot_diff.compare.

Uses only temporary synthetic images. Does not enable gameplay taps
and does not depend on private Level 39 fixtures.
"""

import copy
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from screenshot_diff import compare
from occupancy_mask import build_occupancy_mask
import main


class ScreenshotDiffAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        # Use a modest size that scales bounds within image (approx REFERENCE_SIZE / 5)
        self.size = (216, 444)
        self.before_path = self.root / "before.png"
        self.after_path = self.root / "after.png"
        Image.new("RGB", self.size, (100, 150, 200)).save(self.before_path)
        Image.new("RGB", self.size, (100, 150, 200)).save(self.after_path)

    def tearDown(self):
        self.temp.cleanup()

    def test_synthetic_screenshot_diff_advisory_chain(self):
        """Extend synthetic offline pipeline with screenshot_diff.compare
        chained to occupancy_mask on pure temporary synthetic images.
        Confirms advisory result with actual_firing_verified and
        gameplay_access_enabled remaining False, inputs not mutated,
        occupancy provisional. No private fixtures. Offline/advisory only.
        """
        before_copy = self.before_path.read_bytes()
        after_copy = self.after_path.read_bytes()

        result = compare(self.before_path, self.after_path)

        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("actual_firing_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("gameplay_access_enabled", True))
        self.assertEqual(result.get("changed_cell_count"), 0)
        self.assertEqual(result.get("interpretation"), "candidate_visual_changes_only")

        # Inputs not mutated
        self.assertEqual(self.before_path.read_bytes(), before_copy)
        self.assertEqual(self.after_path.read_bytes(), after_copy)

        # Chain to occupancy on pure synthetic board
        occupancy_board = [["red", "cyan"], ["green", "blue"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            compare(123, self.after_path)
        with self.assertRaises((TypeError, ValueError)):
            compare(self.before_path, 42)
        with self.assertRaises((TypeError, ValueError)):
            compare(None, self.after_path)

        # Different sizes
        other = self.root / "other.png"
        Image.new("RGB", (100, 100), (0, 0, 0)).save(other)
        with self.assertRaises(ValueError):
            compare(self.before_path, other)

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(result, "game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
