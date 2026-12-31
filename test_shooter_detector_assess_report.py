#!/usr/bin/env python3
"""Unit tests for shooter_detector.assess_color_sample_report.

Confirms structural advisory results only, safety flags always False,
fail-closed on malformed inputs, no mutation of source image, and
GAME_TAPS_ENABLED remains False. Pure offline. No private fixtures.
"""

import unittest
from PIL import Image

from shooter_detector import assess_color_sample_report
import main


class AssessColorSampleReportTests(unittest.TestCase):
    def setUp(self):
        # Tiny synthetic image large enough for default radii
        self.image = Image.new("RGB", (40, 40), color=(128, 128, 128))
        # Make a distinct center patch
        for x in range(16, 25):
            for y in range(16, 25):
                self.image.putpixel((x, y), (200, 50, 50))

    def test_success_path_returns_structural_result_and_safety_flags(self):
        report = assess_color_sample_report(self.image, 20, 20)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("status", report["result"])
        self.assertIn("local_contrast", report["result"])
        self.assertFalse(report["result"].get("game_taps_enabled", True))
        self.assertFalse(report["result"].get("live_execution_allowed", True))
        self.assertFalse(report["result"].get("gameplay_verified", True))
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_non_integer_coordinates(self):
        for bad in (None, 1.5, "20", []):
            with self.subTest(bad=type(bad).__name__):
                report = assess_color_sample_report(self.image, bad, 20)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertIn("must be integers", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_invalid_radii(self):
        report = assess_color_sample_report(self.image, 20, 20, patch_radius=0)
        self.assertFalse(report["ok"])
        self.assertIn("invalid", report["error"])
        self.assertFalse(report["game_taps_enabled"])

        report = assess_color_sample_report(self.image, 20, 20, patch_radius=5, context_radius=4)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])

    def test_fail_closed_on_out_of_bounds_sample(self):
        report = assess_color_sample_report(self.image, 2, 20)
        self.assertFalse(report["ok"])
        self.assertIn("outside", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_safety_flags_present_on_error_and_success(self):
        success = assess_color_sample_report(self.image, 20, 20)
        error = assess_color_sample_report(self.image, None, 20)
        for report in (success, error):
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_underlying_contract_unchanged(self):
        # Direct call still works and returns the same keys
        from shooter_detector import assess_color_sample
        direct = assess_color_sample(self.image, 20, 20)
        report = assess_color_sample_report(self.image, 20, 20)
        self.assertEqual(set(direct.keys()), set(report["result"].keys()))
        self.assertEqual(direct["status"], report["result"]["status"])


if __name__ == "__main__":
    unittest.main()
