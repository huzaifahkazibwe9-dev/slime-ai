#!/usr/bin/env python3
"""Additional edge-case regressions for shooter_detector pure helpers.

Fail-closed TypeError/ValueError on invalid dimensions for validate_panel_image_size
and build_panel_slot_inventory. Pure synthetic paths exercise colour identification,
scaling, and panel inventory construction. All inventory slots keep selectable_candidate=False.
No gameplay verification, live execution, or device results are claimed.
GAME_TAPS_ENABLED remains False. Offline/advisory only. No private fixtures.
"""

import unittest
from PIL import Image
import numpy as np

from shooter_detector import (
    validate_panel_image_size,
    scale_point,
    scale_box,
    identify_color,
    build_panel_slot_inventory,
    assess_color_sample,
    REF_W,
    REF_H,
)


class AdditionalEdgeCaseShooterDetectorTests(unittest.TestCase):
    def test_validate_panel_image_size_rejects_non_integers(self):
        for bad in (None, "1536", 1536.0, True, False, [], {}):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    validate_panel_image_size(bad, 999)
                with self.assertRaises(TypeError):
                    validate_panel_image_size(1536, bad)

    def test_validate_panel_image_size_rejects_non_positive(self):
        for bad in (0, -1, -1536):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_panel_image_size(bad, 999)
                with self.assertRaises(ValueError):
                    validate_panel_image_size(1536, bad)

    def test_validate_panel_image_size_rejects_bad_aspect_ratio(self):
        # Far from REF_W / REF_H
        with self.assertRaises(ValueError):
            validate_panel_image_size(1000, 1000)
        with self.assertRaises(ValueError):
            validate_panel_image_size(2000, 500)

    def test_validate_panel_image_size_accepts_reference_and_near(self):
        self.assertTrue(validate_panel_image_size(REF_W, REF_H))
        # Within 2% tolerance
        self.assertTrue(validate_panel_image_size(REF_W, int(REF_H * 1.01)))
        self.assertTrue(validate_panel_image_size(int(REF_W * 0.99), REF_H))

    def test_identify_color_known_primaries(self):
        cases = [
            ((255, 0, 0), "red"),
            ((0, 255, 0), "green"),
            ((0, 0, 255), "blue"),
            ((255, 255, 0), "yellow"),
            ((0, 0, 0), "black"),
            ((255, 255, 255), "white"),
            ((128, 128, 128), "gray"),
        ]
        for rgb, expected in cases:
            with self.subTest(rgb=rgb):
                result = identify_color(rgb)
                self.assertEqual(result["name"], expected)
                self.assertEqual(result["rgb"], list(rgb))
                self.assertTrue(result["hex"].startswith("#"))
                self.assertEqual(len(result["hsv"]), 3)

    def test_identify_color_does_not_claim_verification(self):
        result = identify_color((200, 100, 50))
        self.assertNotIn("verified", result)
        self.assertFalse(result.get("live_execution_allowed"))
        self.assertFalse(result.get("gameplay_verified"))
        self.assertFalse(result.get("game_taps_enabled"))

    def test_build_panel_slot_inventory_rejects_non_integers(self):
        for bad in (None, "1536", 1536.0, True, False):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    build_panel_slot_inventory(bad, 999)
                with self.assertRaises(TypeError):
                    build_panel_slot_inventory(1536, bad)

    def test_build_panel_slot_inventory_rejects_non_positive(self):
        with self.assertRaises(ValueError):
            build_panel_slot_inventory(0, 999)
        with self.assertRaises(ValueError):
            build_panel_slot_inventory(1536, -1)

    def test_build_panel_slot_inventory_returns_unselectable_slots(self):
        slots = build_panel_slot_inventory(REF_W, REF_H)
        self.assertEqual(len(slots), 12)  # 3 rows x 4 columns
        statuses = {s["status"] for s in slots}
        self.assertEqual(statuses, {"readable", "unrevealed", "partially_occluded"})
        for slot in slots:
            self.assertFalse(slot["selectable_candidate"])
            self.assertIn("id", slot)
            self.assertIn("center", slot)
            self.assertEqual(len(slot["center"]), 2)
        # First row uses known shooter ids
        first_row = [s for s in slots if s["row"] == 1]
        self.assertEqual([s["id"] for s in first_row], ["top_1", "top_2", "top_3", "top_4"])

    def test_scale_point_and_box_simple(self):
        self.assertEqual(scale_point((100, 200), 1.5, 2.0), (150, 400))
        self.assertEqual(scale_box((10, 20, 30, 40), 2.0, 0.5), (20, 10, 60, 20))

    def test_assess_color_sample_fail_closed_on_bad_coords(self):
        img = Image.new("RGB", (200, 200), color=(100, 100, 100))
        with self.assertRaises(TypeError):
            assess_color_sample(img, 1.5, 50)
        with self.assertRaises(ValueError):
            assess_color_sample(img, 5, 5)  # too close to edge for default radii
        with self.assertRaises(ValueError):
            assess_color_sample(img, 50, 50, patch_radius=0)
        with self.assertRaises(ValueError):
            assess_color_sample(img, 50, 50, patch_radius=10, context_radius=5)

    def test_assess_color_sample_synthetic_distinct(self):
        # Uniform background, bright centre patch
        img = Image.new("RGB", (100, 100), color=(20, 20, 20))
        # Draw a bright square in the middle
        pixels = img.load()
        for x in range(40, 60):
            for y in range(40, 60):
                pixels[x, y] = (200, 200, 200)
        result = assess_color_sample(img, 50, 50, patch_radius=4, context_radius=12)
        self.assertIn(result["status"], ("DISTINCT_SAMPLE", "LOW_CONFIDENCE_SAMPLE"))
        self.assertIn("local_contrast", result)
        self.assertIn("method", result)
        self.assertEqual(result["method"], "centre_patch_vs_local_context")
        # Explicit safety flags remain false
        self.assertNotIn("verified", result)
        self.assertFalse(result.get("live_execution_allowed"))
        self.assertFalse(result.get("gameplay_verified"))
        self.assertFalse(result.get("game_taps_enabled"))


if __name__ == "__main__":
    unittest.main()
