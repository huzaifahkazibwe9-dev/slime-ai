import unittest
from game_state import GameState, Shooter
from dynamic_board_simulator import simulate_dynamic_board, simulate_dynamic_board_report


def _state(board=None, colour="red", ammo=5, direction="right", x=-1, y=0):
    if board is None:
        board = [["red", "red", "red"]]
    return GameState(
        board=board,
        shooters={"S1": Shooter("S1", colour, ammo, direction, x, y, accessible=True)}
    )


class SimulateDynamicBoardReportTests(unittest.TestCase):
    def test_valid_synthetic_succeeds(self):
        state = _state()
        report = simulate_dynamic_board_report(state, "S1")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["pixels_removed"], 3)
        self.assertEqual(report["result"]["remaining_ammo"], 2)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_gamestate(self):
        report = simulate_dynamic_board_report("not-a-state", "S1")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_unknown_shooter(self):
        report = simulate_dynamic_board_report(_state(), "UNKNOWN")
        self.assertFalse(report["ok"])
        self.assertIn("Unknown shooter", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_invalid_max_shots(self):
        report = simulate_dynamic_board_report(_state(), "S1", max_shots=0)
        self.assertFalse(report["ok"])
        self.assertIn("positive integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_consume_state_not_bool(self):
        report = simulate_dynamic_board_report(_state(), "S1", consume_state=1)
        self.assertFalse(report["ok"])
        self.assertIn("bool", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_empty_board_succeeds(self):
        state = _state([[None, None]])
        report = simulate_dynamic_board_report(state, "S1")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["pixels_removed"], 0)
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_success_and_error(self):
        ok_report = simulate_dynamic_board_report(_state(), "S1")
        err_report = simulate_dynamic_board_report(None, "S1")
        for r in (ok_report, err_report):
            self.assertIn("game_taps_enabled", r)
            self.assertIn("live_execution_allowed", r)
            self.assertIn("gameplay_verified", r)
            self.assertFalse(r["game_taps_enabled"])
            self.assertFalse(r["live_execution_allowed"])
            self.assertFalse(r["gameplay_verified"])

    def test_no_input_mutation_on_error(self):
        state = _state()
        original_board = [row[:] for row in state.board]
        original_ammo = state.shooters["S1"].ammo
        simulate_dynamic_board_report(None, "S1")
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)
        simulate_dynamic_board_report(state, None)
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)

    def test_source_state_preserved_on_success_when_not_consuming(self):
        state = _state()
        original_board = [row[:] for row in state.board]
        report = simulate_dynamic_board_report(state, "S1", consume_state=False)
        self.assertTrue(report["ok"])
        self.assertEqual(state.board, original_board)
        self.assertTrue(report["result"]["source_state_unchanged"])


if __name__ == "__main__":
    unittest.main()
