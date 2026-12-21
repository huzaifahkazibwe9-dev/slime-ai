import copy
import unittest

from firing_simulator import simulate, validate_board


def _valid_board(fill="cyan"):
    return [[fill] * 35 for _ in range(35)]


class FiringSimulatorEdgeCaseTests(unittest.TestCase):
    def test_validate_board_rejects_non_list(self):
        with self.assertRaises(TypeError):
            validate_board(None)
        with self.assertRaises(TypeError):
            validate_board("not a board")
        with self.assertRaises(TypeError):
            validate_board(123)

    def test_validate_board_rejects_wrong_dimensions(self):
        with self.assertRaises(ValueError):
            validate_board([["cyan"] * 35])  # too few rows
        with self.assertRaises(ValueError):
            validate_board([["cyan"] * 34 for _ in range(35)])  # short row

    def test_validate_board_rejects_non_list_row_or_bad_cells(self):
        board = _valid_board()
        board[0] = "not a list"
        with self.assertRaises(TypeError):
            validate_board(board)

        board = _valid_board()
        board[1][2] = None
        with self.assertRaises(TypeError):
            validate_board(board)

        board = _valid_board()
        board[3][4] = True
        with self.assertRaises(TypeError):
            validate_board(board)

        board = _valid_board()
        board[5][6] = "   "
        with self.assertRaises(ValueError):
            validate_board(board)

    def test_simulate_rejects_malformed_direction_lane_ammo_colour(self):
        board = _valid_board()
        with self.assertRaises(TypeError):
            simulate(board, None, 0, "cyan", 1)
        with self.assertRaises(ValueError):
            simulate(board, "diagonal", 0, "cyan", 1)
        with self.assertRaises(TypeError):
            simulate(board, "top_down", True, "cyan", 1)  # bool is not int
        with self.assertRaises(ValueError):
            simulate(board, "top_down", -1, "cyan", 1)
        with self.assertRaises(ValueError):
            simulate(board, "top_down", 35, "cyan", 1)
        with self.assertRaises(TypeError):
            simulate(board, "top_down", 0, "cyan", True)
        with self.assertRaises(ValueError):
            simulate(board, "top_down", 0, "cyan", -1)
        with self.assertRaises(TypeError):
            simulate(board, "top_down", 0, None, 1)
        with self.assertRaises(TypeError):
            simulate(board, "top_down", 0, 123, 1)
        with self.assertRaises(ValueError):
            simulate(board, "top_down", 0, "", 1)
        with self.assertRaises(ValueError):
            simulate(board, "top_down", 0, "   ", 1)

    def test_valid_synthetic_path_leaves_input_unmutated(self):
        board = _valid_board()
        original = copy.deepcopy(board)
        result = simulate(board, "top_down", 4, "cyan", 3)
        self.assertEqual(board, original)
        self.assertEqual(result["shots_used"], 3)
        self.assertEqual(result["removed_count"], 3)
        self.assertEqual(result["status"], "AMMO_EXHAUSTED")
        # No verification or live-execution claims on pure synthetic result.
        self.assertNotIn("gameplay_verified", result)
        self.assertNotIn("game_taps_enabled", result)


if __name__ == "__main__":
    unittest.main()
