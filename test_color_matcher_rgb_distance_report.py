import unittest
import math
from color_matcher import rgb_distance_report, rgb_distance


class RgbDistanceReportTests(unittest.TestCase):
    def test_valid_synthetic_success(self):
        report = rgb_distance_report([0, 0, 0], [3, 4, 0])
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertAlmostEqual(report["result"], 5.0)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_function_preserved(self):
        a, b = [10, 20, 30], [10, 20, 40]
        direct = rgb_distance(a, b)
        report = rgb_distance_report(a, b)
        self.assertTrue(report["ok"])
        self.assertAlmostEqual(report["result"], direct)

    def test_typeerror_on_non_sequence(self):
        report = rgb_distance_report(None, [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a length-3 sequence", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_on_wrong_length(self):
        report = rgb_distance_report([1, 2], [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertIn("length-3", report["error"])

    def test_typeerror_on_bool_channel(self):
        report = rgb_distance_report([True, 0, 0], [0, 0, 0])
        self.assertFalse(report["ok"])
        self.assertIn("finite number", report["error"])

    def test_valueerror_on_non_finite(self):
        report = rgb_distance_report([float("nan"), 0, 0], [0, 0, 0])
        self.assertFalse(report["ok"])
        self.assertIn("finite", report["error"])

    def test_flags_present_on_error(self):
        report = rgb_distance_report("bad", [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        a = [1, 2, 3]
        b = [4, 5, 6]
        before_a = a[:]
        before_b = b[:]
        rgb_distance_report(a, b)
        self.assertEqual(a, before_a)
        self.assertEqual(b, before_b)


if __name__ == "__main__":
    unittest.main()
