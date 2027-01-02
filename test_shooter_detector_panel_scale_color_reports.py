"""Unit tests for shooter_detector report wrappers:
validate_panel_image_size_report, identify_color_report,
scale_point_report, scale_box_report.

Fail-closed TypeError/ValueError on malformed inputs surface as ok=False.
Valid synthetic inputs return ok=True with result, no input mutation, and
explicit safety flags (game_taps_enabled=False, etc.).
GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import copy
import unittest

from shooter_detector import (
    validate_panel_image_size,
    validate_panel_image_size_report,
    identify_color,
    identify_color_report,
    scale_point,
    scale_point_report,
    scale_box,
    scale_box_report,
    REF_W,
    REF_H,
)


class ValidatePanelImageSizeReportTests(unittest.TestCase):
    def test_valid_reference_size_ok(self):
        report = validate_panel_image_size_report(REF_W, REF_H)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_scaled_size_ok(self):
        report = validate_panel_image_size_report(REF_W // 2, REF_H // 2)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])

    def test_underlying_function_preserved(self):
        direct = validate_panel_image_size(REF_W, REF_H)
        report = validate_panel_image_size_report(REF_W, REF_H)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_typeerror_on_non_int_dimensions(self):
        for bad in ((1.5, 100), (100, 1.5), (True, 100), (100, None)):
            with self.subTest(bad=bad):
                report = validate_panel_image_size_report(bad[0], bad[1])
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIn("integers", report["error"])
                self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_on_non_positive(self):
        report = validate_panel_image_size_report(0, 100)
        self.assertFalse(report["ok"])
        self.assertIn("positive", report["error"])

    def test_valueerror_on_bad_aspect_ratio(self):
        report = validate_panel_image_size_report(100, 100)
        self.assertFalse(report["ok"])
        self.assertIn("aspect ratio", report["error"])

    def test_flags_present_on_error(self):
        report = validate_panel_image_size_report(-1, -1)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


class IdentifyColorReportTests(unittest.TestCase):
    def test_valid_red_ok(self):
        report = identify_color_report((255, 0, 0))
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["name"], "red")
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_black_ok(self):
        report = identify_color_report((0, 0, 0))
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["name"], "black")

    def test_underlying_function_preserved(self):
        rgb = (10, 200, 30)
        direct = identify_color(rgb)
        report = identify_color_report(rgb)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_typeerror_on_non_sequence(self):
        report = identify_color_report(None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_error_on_short_sequence(self):
        report = identify_color_report((1, 2))
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])

    def test_flags_present_on_error(self):
        report = identify_color_report("not-rgb")
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        rgb = [128, 64, 32]
        before = copy.deepcopy(rgb)
        identify_color_report(rgb)
        self.assertEqual(rgb, before)


class ScalePointReportTests(unittest.TestCase):
    def test_valid_synthetic_success(self):
        report = scale_point_report((10, 20), 2.0, 0.5)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], (20, 10))
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_function_preserved(self):
        p, sx, sy = (3, 7), 1.5, 2.0
        direct = scale_point(p, sx, sy)
        report = scale_point_report(p, sx, sy)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_error_on_none_point(self):
        report = scale_point_report(None, 1.0, 1.0)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_error_on_short_point(self):
        report = scale_point_report((1,), 1.0, 1.0)
        self.assertFalse(report["ok"])

    def test_flags_present_on_error(self):
        report = scale_point_report("bad", 1.0, 1.0)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        p = [4, 8]
        before = p[:]
        scale_point_report(p, 2.0, 2.0)
        self.assertEqual(p, before)


class ScaleBoxReportTests(unittest.TestCase):
    def test_valid_synthetic_success(self):
        report = scale_box_report((10, 20, 30, 40), 2.0, 0.5)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], (20, 10, 60, 20))
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_function_preserved(self):
        b, sx, sy = (0, 0, 100, 50), 0.5, 2.0
        direct = scale_box(b, sx, sy)
        report = scale_box_report(b, sx, sy)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_error_on_none_box(self):
        report = scale_box_report(None, 1.0, 1.0)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)

    def test_flags_present_on_error(self):
        report = scale_box_report(123, 1.0, 1.0)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        b = [1, 2, 3, 4]
        before = b[:]
        scale_box_report(b, 1.0, 1.0)
        self.assertEqual(b, before)


if __name__ == "__main__":
    unittest.main()
