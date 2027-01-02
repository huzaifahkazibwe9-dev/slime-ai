import unittest
from reachability_auditor import trace_lane_report, trace_lane


class TraceLaneReportTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", None, "blue"],
            [None, "red", None],
            ["cyan", "cyan", None],
        ]
        self.first_cell = (0, 0)
        self.direction = "right"
        self.target = "red"

    def test_valid_synthetic_success(self):
        report = trace_lane_report(self.board, self.first_cell, self.direction, self.target)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_function_preserved(self):
        direct = trace_lane(self.board, self.first_cell, self.direction, self.target)
        report = trace_lane_report(self.board, self.first_cell, self.direction, self.target)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_typeerror_on_non_list_board(self):
        report = trace_lane_report(None, self.first_cell, self.direction, self.target)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("board must be a list", report["error"])

    def test_valueerror_on_empty_board(self):
        report = trace_lane_report([], self.first_cell, self.direction, self.target)
        self.assertFalse(report["ok"])
        self.assertIn("non-empty rectangular", report["error"])

    def test_typeerror_on_invalid_first_cell(self):
        report = trace_lane_report(self.board, [0], self.direction, self.target)
        self.assertFalse(report["ok"])
        self.assertIn("first_cell", report["error"])

    def test_valueerror_on_empty_target_colour(self):
        report = trace_lane_report(self.board, self.first_cell, self.direction, "   ")
        self.assertFalse(report["ok"])
        self.assertIn("non-empty colour", report["error"])

    def test_flags_present_on_error(self):
        report = trace_lane_report("bad", self.first_cell, self.direction, self.target)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        board_before = [row[:] for row in self.board]
        cell_before = self.first_cell
        trace_lane_report(self.board, self.first_cell, self.direction, self.target)
        self.assertEqual(self.board, board_before)
        self.assertEqual(self.first_cell, cell_before)


if __name__ == "__main__":
    unittest.main()
