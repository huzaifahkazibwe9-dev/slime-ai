import unittest
from firing_simulator import validate_board, validate_board_report


def _valid_board():
    return [["cyan"] * 35 for _ in range(35)]


class FiringSimulatorValidateBoardReportTests(unittest.TestCase):
    def test_valid_board_ok(self):
        board = _valid_board()
        report = validate_board_report(board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_contract_preserved(self):
        board = _valid_board()
        # Underlying function returns None on success and does not raise.
        self.assertIsNone(validate_board(board))
        report = validate_board_report(board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["result"])

    def test_non_list_board(self):
        report = validate_board_report("not a list")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Board must be a list", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_wrong_row_count(self):
        board = [["cyan"] * 35 for _ in range(34)]
        report = validate_board_report(board)
        self.assertFalse(report["ok"])
        self.assertIn("exactly 35 rows", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_non_list_row(self):
        board = _valid_board()
        board[0] = "not a list"
        report = validate_board_report(board)
        self.assertFalse(report["ok"])
        self.assertIn("Every board row must be a list", report["error"])

    def test_wrong_column_count(self):
        board = _valid_board()
        board[5] = ["cyan"] * 34
        report = validate_board_report(board)
        self.assertFalse(report["ok"])
        self.assertIn("35 cells", report["error"])

    def test_non_string_cell(self):
        board = _valid_board()
        board[2][3] = 42
        report = validate_board_report(board)
        self.assertFalse(report["ok"])
        self.assertIn("Invalid board colour label type", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_bool_cell_rejected(self):
        board = _valid_board()
        board[1][1] = True
        report = validate_board_report(board)
        self.assertFalse(report["ok"])
        self.assertIn("Invalid board colour label type", report["error"])

    def test_empty_string_cell(self):
        board = _valid_board()
        board[10][10] = ""
        report = validate_board_report(board)
        self.assertFalse(report["ok"])
        self.assertIn("Invalid board colour label", report["error"])

    def test_whitespace_only_cell(self):
        board = _valid_board()
        board[20][15] = "   "
        report = validate_board_report(board)
        self.assertFalse(report["ok"])
        self.assertIn("Invalid board colour label", report["error"])

    def test_flags_always_present_and_false(self):
        for board in (_valid_board(), None, []):
            report = validate_board_report(board)
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_no_mutation_of_input(self):
        board = _valid_board()
        original_id = id(board)
        original_cell = board[0][0]
        validate_board_report(board)
        self.assertIs(board, board)  # identity
        self.assertEqual(id(board), original_id)
        self.assertEqual(board[0][0], original_cell)
        # Also confirm a failing case does not mutate
        bad = _valid_board()
        bad[0][0] = 99
        validate_board_report(bad)
        self.assertEqual(bad[0][0], 99)


if __name__ == "__main__":
    unittest.main()
