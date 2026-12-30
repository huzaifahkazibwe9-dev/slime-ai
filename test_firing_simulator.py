"""Unit tests for firing_simulator pure offline logic.

These tests exercise validate_board and simulate with synthetic boards only.
They do not load private Level 39 fixtures, perform gameplay actions, or
modify caller boards.
"""

import copy
import unittest

from firing_simulator import simulate, simulate_report, validate_board


def _board(fill="cyan", size=35):
    return [[fill] * size for _ in range(size)]


class FiringSimulatorTests(unittest.TestCase):
    def test_matching_cells_are_removed(self):
        board = _board()
        result = simulate(board, "top_down", 4, "cyan", 10)

        self.assertEqual(result["removed_count"], 10)
        self.assertEqual(result["shots_used"], 10)
        self.assertEqual(result["remaining_ammo"], 0)
        self.assertEqual(result["status"], "AMMO_EXHAUSTED")

    def test_different_colour_blocks_firing(self):
        board = _board()
        board[3][4] = "white"
        result = simulate(board, "top_down", 4, "cyan", 10)

        self.assertEqual(result["removed_count"], 3)
        self.assertEqual(result["status"], "BLOCKED_BY_DIFFERENT_COLOUR")
        self.assertEqual(result["next_cell_colour"], "white")
        self.assertEqual(result["shots_used"], 3)

    def test_bottom_up_fires_upward(self):
        board = _board()
        result = simulate(board, "bottom_up", 2, "cyan", 2)

        self.assertEqual(
            result["removed_cells"],
            [
                {"cell": [34, 2], "colour": "cyan"},
                {"cell": [33, 2], "colour": "cyan"},
            ],
        )

    def test_left_right_fires_rightward(self):
        board = _board()
        result = simulate(board, "left_right", 7, "cyan", 3)

        self.assertEqual(
            result["removed_cells"],
            [
                {"cell": [7, 0], "colour": "cyan"},
                {"cell": [7, 1], "colour": "cyan"},
                {"cell": [7, 2], "colour": "cyan"},
            ],
        )

    def test_right_left_fires_leftward(self):
        board = _board()
        result = simulate(board, "right_left", 8, "cyan", 2)

        self.assertEqual(
            result["removed_cells"],
            [
                {"cell": [8, 34], "colour": "cyan"},
                {"cell": [8, 33], "colour": "cyan"},
            ],
        )

    def test_original_board_remains_unchanged(self):
        board = _board()
        original = copy.deepcopy(board)
        simulate(board, "top_down", 0, "cyan", 5)
        self.assertEqual(board, original)

    def test_firing_stops_at_board_boundary(self):
        board = _board()
        result = simulate(board, "top_down", 0, "cyan", 40)

        self.assertEqual(result["removed_count"], 35)
        self.assertEqual(result["status"], "LANE_CLEARED")
        self.assertEqual(result["shots_used"], 35)
        self.assertEqual(result["remaining_ammo"], 5)
        self.assertIsNone(result["next_cell"])

    def test_zero_ammo_exhausts_immediately(self):
        board = _board()
        result = simulate(board, "top_down", 0, "cyan", 0)

        self.assertEqual(result["shots_used"], 0)
        self.assertEqual(result["removed_count"], 0)
        self.assertEqual(result["status"], "AMMO_EXHAUSTED")
        self.assertEqual(result["remaining_ammo"], 0)

    def test_empty_string_colour_rejected(self):
        board = _board()
        with self.assertRaises(ValueError):
            simulate(board, "top_down", 0, "", 1)

    def test_negative_ammo_rejected(self):
        board = _board()
        with self.assertRaises(ValueError):
            simulate(board, "top_down", 0, "cyan", -1)

    def test_boolean_ammo_rejected(self):
        board = _board()
        with self.assertRaises(TypeError):
            simulate(board, "top_down", 0, "cyan", True)

    def test_lane_out_of_range_rejected(self):
        board = _board()
        with self.assertRaises(ValueError):
            simulate(board, "top_down", 35, "cyan", 1)
        with self.assertRaises(ValueError):
            simulate(board, "top_down", -1, "cyan", 1)

    def test_unknown_direction_rejected(self):
        board = _board()
        with self.assertRaises(ValueError):
            simulate(board, "diagonal", 0, "cyan", 1)

    def test_invalid_board_shape_rejected(self):
        with self.assertRaises(ValueError):
            validate_board([["cyan"] * 35])  # too few rows
        with self.assertRaises(ValueError):
            validate_board([["cyan"] * 34 for _ in range(35)])  # short row
        with self.assertRaises(TypeError):
            validate_board([[1] * 35 for _ in range(35)])  # non-string cell
        with self.assertRaises(TypeError):
            validate_board("not a board")  # non-list board
        with self.assertRaises(TypeError):
            validate_board([["cyan"] * 35 for _ in range(34)] + ["not a row"])  # non-list row

    def test_simulated_board_has_none_for_removed_cells(self):
        board = _board()
        result = simulate(board, "top_down", 0, "cyan", 2)
        simulated = result["simulated_board"]
        self.assertIsNone(simulated[0][0])
        self.assertIsNone(simulated[1][0])
        self.assertEqual(simulated[2][0], "cyan")
        # Caller board unchanged
        self.assertEqual(board[0][0], "cyan")


    def test_whitespace_only_board_cell_rejected(self):
        board = _board()
        board[0][0] = "   "
        with self.assertRaises(ValueError) as cm:
            simulate(board, "top_down", 0, "red", 1)
        self.assertIn("Invalid board colour label", str(cm.exception))

    def test_empty_string_board_cell_rejected(self):
        board = _board()
        board[5][10] = ""
        with self.assertRaises(ValueError) as cm:
            simulate(board, "top_down", 0, "red", 1)
        self.assertIn("Invalid board colour label", str(cm.exception))

    def test_none_board_cell_rejected(self):
        board = _board()
        board[1][1] = None
        with self.assertRaises(TypeError) as cm:
            simulate(board, "top_down", 0, "red", 1)
        self.assertIn("Invalid board colour label type", str(cm.exception))

    def test_internal_whitespace_board_cell_accepted(self):
        board = _board()
        board[0][0] = "red blue"
        result = simulate(board, "top_down", 0, "red", 1)
        self.assertIsInstance(result, dict)

    def test_simulate_rejects_invalid_types(self):
        board = _board()
        invalid_boards = [None, "board", 35, True, {"a": 1}]
        for bad in invalid_boards:
            with self.subTest(board=bad):
                with self.assertRaises(TypeError):
                    simulate(bad, "top_down", 0, "cyan", 1)

        invalid_dirs = [None, 1, True, ["top_down"]]
        for bad in invalid_dirs:
            with self.subTest(direction=bad):
                with self.assertRaises(TypeError):
                    simulate(board, bad, 0, "cyan", 1)

        invalid_lanes = [None, 0.5, "0", True, [0]]
        for bad in invalid_lanes:
            with self.subTest(lane=bad):
                with self.assertRaises(TypeError):
                    simulate(board, "top_down", bad, "cyan", 1)

        invalid_colours = [None, 1, True, ["cyan"]]
        for bad in invalid_colours:
            with self.subTest(colour=bad):
                with self.assertRaises(TypeError):
                    simulate(board, "top_down", 0, bad, 1)

        invalid_ammos = [None, 1.5, "1", True, [1]]
        for bad in invalid_ammos:
            with self.subTest(ammo=bad):
                with self.assertRaises(TypeError):
                    simulate(board, "top_down", 0, "cyan", bad)


    def test_safety_flags_always_disabled(self):
        board = _board()
        result = simulate(board, "top_down", 0, "cyan", 5)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])


class FiringSimulatorReportTests(unittest.TestCase):
    def test_valid_synthetic_matching_shot_returns_ok_true(self):
        board = _board()
        original = copy.deepcopy(board)
        report = simulate_report(board, "top_down", 4, "cyan", 10)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsNotNone(report["result"])
        self.assertEqual(report["result"]["removed_count"], 10)
        self.assertEqual(report["result"]["status"], "AMMO_EXHAUSTED")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Original board unchanged (simulate works on copy)
        self.assertEqual(board, original)

    def test_typeerror_non_list_board_returns_ok_false(self):
        report = simulate_report("not a board", "top_down", 0, "cyan", 1)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Board must be a list", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_bad_direction_type_returns_ok_false(self):
        board = _board()
        report = simulate_report(board, 123, 0, "cyan", 1)
        self.assertFalse(report["ok"])
        self.assertIn("Direction must be a string", report["error"])

    def test_valueerror_unknown_direction_returns_ok_false(self):
        board = _board()
        report = simulate_report(board, "diagonal", 0, "cyan", 1)
        self.assertFalse(report["ok"])
        self.assertIn("Unknown direction", report["error"])

    def test_typeerror_bad_lane_type_returns_ok_false(self):
        board = _board()
        report = simulate_report(board, "top_down", "zero", "cyan", 1)
        self.assertFalse(report["ok"])
        self.assertIn("Lane must be an integer", report["error"])

    def test_valueerror_lane_out_of_range_returns_ok_false(self):
        board = _board()
        report = simulate_report(board, "top_down", 35, "cyan", 1)
        self.assertFalse(report["ok"])
        self.assertIn("Lane must be an integer from 0 to 34", report["error"])

    def test_typeerror_bad_ammo_type_returns_ok_false(self):
        board = _board()
        report = simulate_report(board, "top_down", 0, "cyan", True)
        self.assertFalse(report["ok"])
        self.assertIn("Ammo must be an integer", report["error"])

    def test_valueerror_negative_ammo_returns_ok_false(self):
        board = _board()
        report = simulate_report(board, "top_down", 0, "cyan", -1)
        self.assertFalse(report["ok"])
        self.assertIn("Ammo must be a non-negative integer", report["error"])

    def test_typeerror_bad_colour_type_returns_ok_false(self):
        board = _board()
        report = simulate_report(board, "top_down", 0, 42, 1)
        self.assertFalse(report["ok"])
        self.assertIn("Shooter colour must be a string", report["error"])

    def test_valueerror_empty_colour_returns_ok_false(self):
        board = _board()
        report = simulate_report(board, "top_down", 0, "   ", 1)
        self.assertFalse(report["ok"])
        self.assertIn("Shooter colour must be a non-empty", report["error"])

    def test_flags_present_on_success_and_error(self):
        board = _board()
        success = simulate_report(board, "top_down", 0, "cyan", 1)
        failure = simulate_report(None, "top_down", 0, "cyan", 1)
        for report in (success, failure):
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation_on_error_path(self):
        board = _board()
        original = copy.deepcopy(board)
        report = simulate_report(board, "bad", 0, "cyan", 1)
        self.assertFalse(report["ok"])
        self.assertEqual(board, original)

if __name__ == "__main__":
    unittest.main()
