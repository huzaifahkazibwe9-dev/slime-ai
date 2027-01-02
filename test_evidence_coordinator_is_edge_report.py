import unittest
from evidence_coordinator import is_edge_report, is_edge


class IsEdgeReportTests(unittest.TestCase):
    def test_valid_synthetic_success_edge(self):
        report = is_edge_report(0, 0, 10, 10)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_synthetic_success_interior(self):
        report = is_edge_report(5, 5, 10, 10)
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_underlying_function_preserved(self):
        direct = is_edge(1, 1, 8, 8)
        report = is_edge_report(1, 1, 8, 8)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_valueerror_on_invalid_width(self):
        report = is_edge_report(0, 0, 5, 5, width=0)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Invalid edge width", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_on_board_too_small(self):
        report = is_edge_report(0, 0, 3, 3, width=2)
        self.assertFalse(report["ok"])
        self.assertIn("Invalid edge width", report["error"])

    def test_typeerror_on_non_numeric(self):
        report = is_edge_report("0", 0, 10, 10)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        # Underlying raises TypeError on comparison
        self.assertTrue(report["error"])

    def test_flags_present_on_error(self):
        report = is_edge_report(0, 0, 1, 1)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_custom_width_success(self):
        report = is_edge_report(1, 1, 10, 10, width=1)
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])  # interior for width=1

    def test_no_mutation_of_defaults(self):
        # width default is not mutated
        report1 = is_edge_report(0, 0, 10, 10)
        report2 = is_edge_report(0, 0, 10, 10, width=1)
        self.assertTrue(report1["ok"])
        self.assertTrue(report2["ok"])


if __name__ == "__main__":
    unittest.main()
