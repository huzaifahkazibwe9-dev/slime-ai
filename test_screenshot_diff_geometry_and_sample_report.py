"""Unit tests for screenshot_diff board_geometry_report, cell_sample_report,
and colour_difference_report.

Fail-closed TypeError/ValueError on malformed inputs surface as ok=False.
Valid synthetic inputs return ok=True with result, no input mutation, and
explicit safety flags (game_taps_enabled=False, etc.).
GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import copy
import unittest
from PIL import Image

from screenshot_diff import (
    board_geometry,
    board_geometry_report,
    cell_sample,
    cell_sample_report,
    colour_difference,
    colour_difference_report,
    COLS,
    ROWS,
    REFERENCE_SIZE,
    REFERENCE_BOUNDS,
)


class BoardGeometryReportTests(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGB", REFERENCE_SIZE, (128, 128, 128))

    def test_valid_synthetic_success(self):
        report = board_geometry_report(self.image)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], tuple)
        self.assertEqual(len(report["result"]), 4)
        self.assertEqual(report["result"], REFERENCE_BOUNDS)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_function_preserved(self):
        direct = board_geometry(self.image)
        report = board_geometry_report(self.image)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_scaled_image(self):
        scaled = Image.new("RGB", (2160, 4440), (0, 0, 0))
        report = board_geometry_report(scaled)
        self.assertTrue(report["ok"])
        left, top, right, bottom = report["result"]
        self.assertAlmostEqual(left, REFERENCE_BOUNDS[0] * 2)
        self.assertAlmostEqual(top, REFERENCE_BOUNDS[1] * 2)

    def test_typeerror_on_missing_size(self):
        report = board_geometry_report(object())
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("image must be a PIL Image", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_on_non_positive_size(self):
        bad = Image.new("RGB", (0, 100), (0, 0, 0))
        report = board_geometry_report(bad)
        self.assertFalse(report["ok"])
        self.assertIn("positive finite numbers", report["error"])

    def test_flags_present_on_error(self):
        report = board_geometry_report(None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        size_before = self.image.size
        board_geometry_report(self.image)
        self.assertEqual(self.image.size, size_before)


class CellSampleReportTests(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGB", REFERENCE_SIZE, (100, 150, 200))
        self.bounds = REFERENCE_BOUNDS

    def test_valid_synthetic_success(self):
        report = cell_sample_report(self.image, self.bounds, 0, 0)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], tuple)
        self.assertEqual(len(report["result"]), 3)
        # Uniform image should yield the fill colour (approximately, due to median).
        self.assertEqual(report["result"], (100, 150, 200))
        self.assertFalse(report["game_taps_enabled"])

    def test_underlying_function_preserved(self):
        direct = cell_sample(self.image, self.bounds, 5, 3)
        report = cell_sample_report(self.image, self.bounds, 5, 3)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_typeerror_on_bad_bounds_type(self):
        report = cell_sample_report(self.image, "bad", 0, 0)
        self.assertFalse(report["ok"])
        self.assertIn("bounds must be a length-4 sequence", report["error"])

    def test_valueerror_on_out_of_range_col(self):
        report = cell_sample_report(self.image, self.bounds, COLS, 0)
        self.assertFalse(report["ok"])
        self.assertIn("must be in [0,", report["error"])

    def test_typeerror_on_bool_col(self):
        report = cell_sample_report(self.image, self.bounds, True, 0)
        self.assertFalse(report["ok"])
        self.assertIn("must be integers (not bool)", report["error"])

    def test_flags_present_on_error(self):
        report = cell_sample_report(self.image, self.bounds, -1, 0)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        bounds_before = copy.deepcopy(self.bounds)
        cell_sample_report(self.image, self.bounds, 1, 1)
        self.assertEqual(self.bounds, bounds_before)


class ColourDifferenceReportTests(unittest.TestCase):
    def test_valid_synthetic_success(self):
        report = colour_difference_report((10, 20, 30), (10, 20, 30))
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], 0.0)
        self.assertFalse(report["game_taps_enabled"])

    def test_nonzero_difference(self):
        report = colour_difference_report((0, 0, 0), (30, 0, 0))
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 10.0)

    def test_underlying_function_preserved(self):
        a, b = (5, 15, 25), (10, 20, 30)
        direct = colour_difference(a, b)
        report = colour_difference_report(a, b)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_typeerror_on_wrong_length(self):
        report = colour_difference_report((1, 2), (3, 4, 5))
        self.assertFalse(report["ok"])
        self.assertIn("length-3 sequence", report["error"])

    def test_valueerror_on_non_finite(self):
        report = colour_difference_report((1, 2, float("nan")), (4, 5, 6))
        self.assertFalse(report["ok"])
        self.assertIn("finite number", report["error"])

    def test_typeerror_on_bool_channel(self):
        report = colour_difference_report((True, 0, 0), (0, 0, 0))
        self.assertFalse(report["ok"])
        self.assertIn("finite number (not bool)", report["error"])

    def test_flags_present_on_error(self):
        report = colour_difference_report(None, (1, 2, 3))
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        a = [10, 20, 30]
        b = (40, 50, 60)
        a_before = a[:]
        colour_difference_report(a, b)
        self.assertEqual(a, a_before)


if __name__ == "__main__":
    unittest.main()
