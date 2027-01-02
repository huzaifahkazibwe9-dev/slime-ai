"""Additional edge-case regressions for dynamic_board_simulator.

Fail-closed TypeError/ValueError on malformed inputs. Pure synthetic valid
path leaves source state unmutated, sets advisory flags false, and never
claims gameplay verification or enables taps.
"""
import copy
import unittest

from game_state import GameState, Shooter
from dynamic_board_simulator import inspect_lane, simulate_dynamic_board


class DynamicBoardSimulatorEdgeCaseTests(unittest.TestCase):
    def _valid_state(self):
        board = [["red", None, "blue"]]
        shooter = Shooter("S1", "red", 3, direction="right", x=-1, y=0, accessible=True)
        return GameState(board=board, shooters={"S1": shooter})

    def test_inspect_lane_rejects_non_gamestate(self):
        with self.assertRaises(TypeError):
            inspect_lane(None, "S1")
        with self.assertRaises(TypeError):
            inspect_lane({"board": []}, "S1")
        with self.assertRaises(TypeError):
            inspect_lane(object(), "S1")

    def test_inspect_lane_rejects_bad_shooter_id(self):
        state = self._valid_state()
        for bad in (None, "", "   ", True, False, 1, 1.5, []):
            with self.assertRaises(TypeError):
                inspect_lane(state, bad)

    def test_inspect_lane_rejects_unknown_shooter(self):
        state = self._valid_state()
        with self.assertRaises(ValueError):
            inspect_lane(state, "MISSING")

    def test_inspect_lane_rejects_invalid_direction(self):
        state = self._valid_state()
        state.shooters["S1"].direction = "diagonal"
        with self.assertRaises(ValueError):
            inspect_lane(state, "S1")

    def test_simulate_rejects_non_gamestate(self):
        with self.assertRaises(TypeError):
            simulate_dynamic_board(None, "S1")
        with self.assertRaises(TypeError):
            simulate_dynamic_board("not a state", "S1")

    def test_simulate_rejects_invalid_gamestate(self):
        # Ragged / non-list board forces validate() failure
        bad = GameState(board=[[123]])
        with self.assertRaises(ValueError):
            simulate_dynamic_board(bad, "S1")

    def test_simulate_rejects_bad_shooter_id(self):
        state = self._valid_state()
        for bad in (None, "", "   ", True, 42, []):
            with self.assertRaises((TypeError, ValueError)):
                simulate_dynamic_board(state, bad)

    def test_simulate_rejects_bad_max_shots(self):
        state = self._valid_state()
        for bad in (True, False, 0, -1, 1.5, "1", []):
            with self.assertRaises(ValueError):
                simulate_dynamic_board(state, "S1", max_shots=bad)

    def test_simulate_rejects_non_bool_consume_state(self):
        state = self._valid_state()
        with self.assertRaises(TypeError):
            simulate_dynamic_board(state, "S1", consume_state=1)
        with self.assertRaises(TypeError):
            simulate_dynamic_board(state, "S1", consume_state="yes")

    def test_valid_synthetic_path_is_advisory_and_unmutated(self):
        state = self._valid_state()
        original_board = copy.deepcopy(state.board)
        original_ammo = state.shooters["S1"].ammo
        result = simulate_dynamic_board(state, "S1", max_shots=1)

        # Source unchanged
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)
        self.assertTrue(result["source_state_unchanged"])
        self.assertTrue(result["source_state_integrity_checked"])

        # Advisory flags only
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertFalse(result["game_taps_enabled"])

        # Basic correctness on synthetic data
        self.assertGreaterEqual(result["shots_attempted"], 1)
        self.assertIn("final_board", result)
        self.assertIsInstance(result["final_board"], list)

    def test_consume_state_true_still_advisory(self):
        state = self._valid_state()
        result = simulate_dynamic_board(state, "S1", consume_state=True)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        # When consume_state=True the input may be mutated by design, but
        # the report must still declare no live actions.
        self.assertFalse(result["gameplay_actions_performed"])


if __name__ == "__main__":
    unittest.main()
