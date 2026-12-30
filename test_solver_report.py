import unittest
import copy
from game_state import GameState, Shooter
from solver import simulate_shot_report


def make_minimal_state():
    state = GameState(
        board=[
            [None, "red", None],
            [None, None, None],
            [None, None, None],
        ],
        shooters={},
    )
    state.shooters["R1"] = Shooter("R1", "red", 5, "right", -1, 0)
    return state


class SolverReportTests(unittest.TestCase):
    def test_valid_synthetic_shot(self):
        state = make_minimal_state()
        wrapped = simulate_shot_report(state, "R1")
        self.assertTrue(wrapped["ok"])
        self.assertIsNone(wrapped["error"])
        self.assertIsNotNone(wrapped["result"])
        self.assertTrue(wrapped["result"].fired)
        self.assertTrue(wrapped["result"].removed)
        self.assertFalse(wrapped["game_taps_enabled"])
        self.assertFalse(wrapped["live_execution_allowed"])
        self.assertFalse(wrapped["gameplay_verified"])

    def test_type_error_non_gamestate(self):
        wrapped = simulate_shot_report(None, "R1")
        self.assertFalse(wrapped["ok"])
        self.assertIsNone(wrapped["result"])
        self.assertIn("Expected a GameState", wrapped["error"])
        self.assertFalse(wrapped["game_taps_enabled"])
        self.assertFalse(wrapped["live_execution_allowed"])
        self.assertFalse(wrapped["gameplay_verified"])

    def test_type_error_bad_shooter_id(self):
        state = make_minimal_state()
        wrapped = simulate_shot_report(state, True)
        self.assertFalse(wrapped["ok"])
        self.assertIsNone(wrapped["result"])
        self.assertIn("non-empty string", wrapped["error"])
        self.assertFalse(wrapped["game_taps_enabled"])

    def test_type_error_empty_shooter_id(self):
        state = make_minimal_state()
        wrapped = simulate_shot_report(state, "   ")
        self.assertFalse(wrapped["ok"])
        self.assertIsNone(wrapped["result"])
        self.assertIn("non-empty string", wrapped["error"])
        self.assertFalse(wrapped["gameplay_verified"])

    def test_unknown_shooter_success_path(self):
        state = make_minimal_state()
        wrapped = simulate_shot_report(state, "UNKNOWN")
        self.assertTrue(wrapped["ok"])
        self.assertIsNone(wrapped["error"])
        self.assertFalse(wrapped["result"].fired)
        self.assertEqual(wrapped["result"].reason, "Unknown shooter")
        self.assertFalse(wrapped["game_taps_enabled"])

    def test_no_ammo_success_path(self):
        state = make_minimal_state()
        state.shooters["R1"].ammo = 0
        wrapped = simulate_shot_report(state, "R1")
        self.assertTrue(wrapped["ok"])
        self.assertFalse(wrapped["result"].fired)
        self.assertEqual(wrapped["result"].reason, "No ammunition")
        self.assertFalse(wrapped["live_execution_allowed"])

    def test_safety_flags_on_error(self):
        wrapped = simulate_shot_report("not-a-state", "R1")
        self.assertFalse(wrapped["ok"])
        self.assertFalse(wrapped["game_taps_enabled"])
        self.assertFalse(wrapped["live_execution_allowed"])
        self.assertFalse(wrapped["gameplay_verified"])

    def test_no_mutation_on_error(self):
        state = make_minimal_state()
        original_board = copy.deepcopy(state.board)
        original_ammo = state.shooters["R1"].ammo
        simulate_shot_report(state, True)
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["R1"].ammo, original_ammo)


if __name__ == "__main__":
    unittest.main()
