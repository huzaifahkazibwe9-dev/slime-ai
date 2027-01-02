import unittest
from vision import classify_rgb_report


class ClassifyRgbReportTests(unittest.TestCase):
    def test_valid_synthetic_success_red(self):
        report = classify_rgb_report((255, 0, 0))
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], "red")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_synthetic_success_dark(self):
        report = classify_rgb_report((10, 10, 10))
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], "dark")
        self.assertFalse(report["game_taps_enabled"])

    def test_valid_synthetic_success_white(self):
        report = classify_rgb_report((250, 250, 250))
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], "white")

    def test_typeerror_on_non_sequence(self):
        report = classify_rgb_report(123)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a length-3 sequence", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valueerror_on_wrong_length(self):
        report = classify_rgb_report((255, 0))
        self.assertFalse(report["ok"])
        self.assertIn("length-3 sequence", report["error"])

    def test_typeerror_on_bool_channel(self):
        report = classify_rgb_report((True, 0, 0))
        self.assertFalse(report["ok"])
        self.assertIn("must be a finite number", report["error"])

    def test_valueerror_on_non_finite(self):
        report = classify_rgb_report((float("nan"), 0, 0))
        self.assertFalse(report["ok"])
        self.assertIn("must be finite", report["error"])

    def test_flag_presence_on_error(self):
        report = classify_rgb_report(None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        rgb = [255, 0, 0]
        before = rgb[:]
        classify_rgb_report(rgb)
        self.assertEqual(rgb, before)


if __name__ == "__main__":
    unittest.main()
