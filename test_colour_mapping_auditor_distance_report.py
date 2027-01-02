import unittest
from colour_mapping_auditor import distance_report, distance


class DistanceReportTests(unittest.TestCase):
    def test_valid_synthetic_success_identical(self):
        report = distance_report([0, 0, 0], [0, 0, 0])
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], 0.0)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_synthetic_success_known_distance(self):
        report = distance_report([0, 0, 0], [3, 4, 0])
        self.assertTrue(report["ok"])
        self.assertAlmostEqual(report["result"], 5.0)

    def test_underlying_function_preserved(self):
        a, b = [10, 20, 30], [10, 20, 40]
        direct = distance(a, b)
        report = distance_report(a, b)
        self.assertTrue(report["ok"])
        self.assertAlmostEqual(report["result"], direct)

    def test_typeerror_on_non_sequence(self):
        report = distance_report(None, [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a length-3 sequence", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_on_wrong_length(self):
        report = distance_report([1, 2], [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertIn("must be a length-3 sequence", report["error"])

    def test_typeerror_on_non_numeric_channel(self):
        report = distance_report([1, 2, "3"], [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertIn("must be a finite number", report["error"])

    def test_valueerror_on_non_finite(self):
        report = distance_report([1, 2, float("nan")], [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertIn("must be finite", report["error"])

    def test_typeerror_on_bool_channel(self):
        report = distance_report([True, 2, 3], [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertIn("must be a finite number", report["error"])

    def test_flags_present_on_error(self):
        report = distance_report("bad", [1, 2, 3])
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_mutation_of_inputs(self):
        a = [1, 2, 3]
        b = [4, 5, 6]
        a_copy = list(a)
        b_copy = list(b)
        report = distance_report(a, b)
        self.assertTrue(report["ok"])
        self.assertEqual(a, a_copy)
        self.assertEqual(b, b_copy)

    def test_tuple_inputs_accepted(self):
        report = distance_report((0, 0, 0), (0, 0, 1))
        self.assertTrue(report["ok"])
        self.assertAlmostEqual(report["result"], 1.0)


if __name__ == "__main__":
    unittest.main()
