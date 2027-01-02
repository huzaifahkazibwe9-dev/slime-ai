import unittest
from PIL import Image
from vision import median_rgb_report, median_rgb


class MedianRgbReportTests(unittest.TestCase):
    def setUp(self):
        # 5x5 synthetic solid-red image for deterministic median
        self.img = Image.new("RGB", (5, 5), color=(200, 10, 10))

    def test_valid_synthetic_success(self):
        report = median_rgb_report(self.img, 2, 2)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], (200, 10, 10))
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_function_preserved(self):
        direct = median_rgb(self.img, 2, 2)
        report = median_rgb_report(self.img, 2, 2)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_typeerror_on_non_image(self):
        report = median_rgb_report(None, 2, 2)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("PIL Image-like", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_bool_coordinates(self):
        report = median_rgb_report(self.img, True, 2)
        self.assertFalse(report["ok"])
        self.assertIn("must be integers", report["error"])

    def test_valueerror_on_too_small_coordinates(self):
        report = median_rgb_report(self.img, 0, 2)
        self.assertFalse(report["ok"])
        self.assertIn("at least 1", report["error"])

    def test_valueerror_on_out_of_bounds(self):
        report = median_rgb_report(self.img, 4, 2)
        self.assertFalse(report["ok"])
        self.assertIn("exceeds image bounds", report["error"])

    def test_flags_present_on_error(self):
        report = median_rgb_report("not-an-image", 1, 1)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        # Image is immutable for our purposes; just confirm call does not raise unexpectedly
        before_size = self.img.size
        median_rgb_report(self.img, 2, 2)
        self.assertEqual(self.img.size, before_size)


if __name__ == "__main__":
    unittest.main()
