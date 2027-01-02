#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for shooter_detector pure functions.

Uses only temporary synthetic images and pure RGB values. Does not enable
gameplay taps and does not depend on private Level 39 fixtures.
"""

import copy
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from shooter_detector import (
    assess_color_sample,
    identify_color,
    validate_panel_image_size,
    REF_W,
    REF_H,
)
from occupancy_mask import build_occupancy_mask
import main


class ShooterDetectorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        # Synthetic panel-sized image for assess_color_sample
        self.image = Image.new("RGB", (REF_W, REF_H), (35, 35, 35))
        self.image_path = self.root / "synthetic_panel.png"
        self.image.save(self.image_path)
        self.original_bytes = self.image_path.read_bytes()

    def tearDown(self):
        self.temp.cleanup()

    def test_synthetic_shooter_detector_advisory_chain(self):
        """Extend synthetic offline pipeline with shooter_detector pure functions
        chained to occupancy_mask on pure temporary synthetic images and RGB values.
        Confirms advisory quality flags only (no identity/colour verification claimed),
        fail-closed TypeError/ValueError on invalid dimensions/coordinates,
        occupancy provisional, source image not mutated, and GAME_TAPS_ENABLED remains False.
        No private fixtures. Offline/advisory only.
        """
        # Valid reference panel size
        self.assertTrue(validate_panel_image_size(REF_W, REF_H))

        # Valid user crop aspect ratio
        self.assertTrue(validate_panel_image_size(830, 540))

        # Fail-closed on non-integer dimensions
        with self.assertRaises(TypeError):
            validate_panel_image_size(1536.0, 999)
        with self.assertRaises(TypeError):
            validate_panel_image_size("1536", 999)

        # Fail-closed on non-positive
        with self.assertRaises(ValueError):
            validate_panel_image_size(0, 999)
        with self.assertRaises(ValueError):
            validate_panel_image_size(-100, 999)

        # Fail-closed on wrong aspect ratio (full phone screenshot)
        with self.assertRaises(ValueError):
            validate_panel_image_size(1080, 2220)

        # Distinct colour sample (quality flag only)
        distinct_image = Image.new("RGB", (40, 40), (35, 35, 35))
        distinct_image.paste(Image.new("RGB", (9, 9), (220, 40, 40)), (16, 16))
        distinct = assess_color_sample(distinct_image, 20, 20)
        self.assertEqual(distinct["status"], "DISTINCT_SAMPLE")
        self.assertGreaterEqual(distinct["local_contrast"], 24)
        self.assertFalse(distinct.get("game_taps_enabled", False))
        self.assertFalse(distinct.get("gameplay_verified", False))
        self.assertFalse(distinct.get("colour_verified", False))
        self.assertFalse(distinct.get("identity_verified", False))

        # Low-confidence uniform sample
        uniform = Image.new("RGB", (40, 40), (35, 35, 35))
        low = assess_color_sample(uniform, 20, 20)
        self.assertEqual(low["status"], "LOW_CONFIDENCE_SAMPLE")
        self.assertEqual(low["local_contrast"], 0)
        self.assertFalse(low.get("gameplay_verified", False))

        # Fail-closed on edge sample
        with self.assertRaises(ValueError):
            assess_color_sample(uniform, 5, 20)

        # Fail-closed on non-integer coordinates
        with self.assertRaises(TypeError):
            assess_color_sample(uniform, 20.0, 20)
        with self.assertRaises(TypeError):
            assess_color_sample(uniform, 20, "20")

        # Pure colour identification (advisory name only)
        red = identify_color((220, 40, 40))
        self.assertEqual(red["name"], "red")
        self.assertFalse(red.get("gameplay_verified", False))
        self.assertFalse(red.get("colour_truth_verified", False))

        cyan = identify_color((0, 255, 255))
        self.assertEqual(cyan["name"], "cyan")

        # Source image not mutated
        self.assertEqual(self.image_path.read_bytes(), self.original_bytes)

        # Chain to occupancy_mask on pure synthetic board
        occupancy_board = [["red", "cyan"], ["green", "blue"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["foreground_total"], 2)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
