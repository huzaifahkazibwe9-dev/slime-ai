import unittest
from edge_confidence import analyze_board_report


class EdgeConfidenceReportTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["a", "b", "c", "d"],
            ["e", "f", "g", "h"],
            ["i", "j", "k", "l"],
            ["m", "n", "o", "p"]
        ]

    def test_valid_synthetic_board(self):
        report = analyze_board_report(self.board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsNotNone(report["result"])
        self.assertEqual(report["result"]["total_cells"], 16)
        self.assertEqual(report["result"]["boundary_cells"], 12)
        self.assertEqual(report["result"]["interior_cells"], 4)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_non_list(self):
        report = analyze_board_report("not-a-board")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a list", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_non_list_row(self):
        report = analyze_board_report([["a"], 99])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a list", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_value_error_empty_board(self):
        report = analyze_board_report([])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_ragged(self):
        report = analyze_board_report([["a", "b"], ["c"]])
        self.assertFalse(report["ok"])
        self.assertIn("rectangular", report["error"])

    def test_no_input_mutation(self):
        original = [row[:] for row in self.board]
        analyze_board_report(self.board)
        self.assertEqual(self.board, original)

    def test_safety_flags_on_error(self):
        report = analyze_board_report(None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
