#!/usr/bin/env python3
"""Unit tests for screenshot_diff.compare_report.

Confirms structural advisory results only, safety flags always False,
fail-closed on malformed inputs, underlying contracts preserved.
Pure offline. No private fixtures. Never enables taps.
"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

import screenshot_diff


class ScreenshotDiffReportTests(unittest.TestCase):
    def _make_image(self, path, size=(100, 100), color=(0, 0, 0)):
        img = Image.new("RGB", size, color)
        img.save(path)

    def test_compare_report_success_and_flags(self):
        with TemporaryDirectory() as tmp:
            before = Path(tmp) / "before.png"
            after = Path(tmp) / "after.png"
            self._make_image(before, screenshot_diff.REFERENCE_SIZE)
            self._make_image(after, screenshot_diff.REFERENCE_SIZE)
            report = screenshot_diff.compare_report(before, after)
            self.assertTrue(report["ok"])
            self.assertIsNone(report["error"])
            self.assertIsInstance(report["result"], dict)
            self.assertFalse(report["result"]["game_taps_enabled"])
            self.assertFalse(report["result"]["live_execution_allowed"])
            self.assertFalse(report["result"]["gameplay_verified"])
            self.assertFalse(report["result"]["actual_firing_verified"])
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_compare_report_type_error_fail_closed(self):
        for bad in (None, 123, [], {}):
            with self.subTest(bad=type(bad).__name__):
                report = screenshot_diff.compare_report(bad, "dummy")
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertIn("must be a string or Path", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_compare_report_file_not_found(self):
        report = screenshot_diff.compare_report("/nonexistent/before.png", "/nonexistent/after.png")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_compare_report_size_mismatch(self):
        with TemporaryDirectory() as tmp:
            before = Path(tmp) / "before.png"
            after = Path(tmp) / "after.png"
            self._make_image(before, (100, 100))
            self._make_image(after, (200, 200))
            report = screenshot_diff.compare_report(before, after)
            self.assertFalse(report["ok"])
            self.assertIn("dimensions differ", report["error"])
            self.assertFalse(report["game_taps_enabled"])

    def test_safety_flags_present_on_error_and_success(self):
        with TemporaryDirectory() as tmp:
            before = Path(tmp) / "before.png"
            after = Path(tmp) / "after.png"
            self._make_image(before, screenshot_diff.REFERENCE_SIZE)
            self._make_image(after, screenshot_diff.REFERENCE_SIZE)
            success = screenshot_diff.compare_report(before, after)
        error = screenshot_diff.compare_report(None, None)
        for report in (success, error):
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_underlying_compare_contract_unchanged(self):
        with TemporaryDirectory() as tmp:
            before = Path(tmp) / "before.png"
            after = Path(tmp) / "after.png"
            self._make_image(before, screenshot_diff.REFERENCE_SIZE)
            self._make_image(after, screenshot_diff.REFERENCE_SIZE)
            direct = screenshot_diff.compare(before, after)
            report = screenshot_diff.compare_report(before, after)
            self.assertEqual(set(direct.keys()), set(report["result"].keys()))
            self.assertFalse(report["result"]["game_taps_enabled"])
            # Direct still raises on bad type
            with self.assertRaises(TypeError):
                screenshot_diff.compare(None, None)


if __name__ == "__main__":
    unittest.main()
