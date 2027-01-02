"""Additional edge-case regressions for dynamic_multi_batch.simulate_dynamic_multi_batch.

Fail-closed TypeError/ValueError on malformed inputs. Pure synthetic valid
path leaves source state unmutated, sets advisory flags false, and never
claims gameplay verification or enables taps.
"""
import copy
import unittest

from game_state import GameState, Shooter
from conveyor_simulator import SimulatorConfig
from dynamic_multi_batch import simulate_dynamic_multi_batch


class DynamicMultiBatchEdgeCaseTests(unittest.TestCase):
    def _valid_state(self):
        board = [["red", None]]
        shooter = Shooter(
            id="S1", color="red", ammo=2,
            direction="right", x=-1, y=0, accessible=True,
        )
        return GameState(board=board, shooters={"S1": shooter})

    def test_rejects_non_gamestate(self):
        for bad in (None, {"board": []}, "state", 42, []):
            with self.assertRaises(TypeError):
                simulate_dynamic_multi_batch(bad, [])

    def test_rejects_invalid_gamestate(self):
        bad = GameState(board=[[123]])  # non-string cell
        with self.assertRaises(ValueError):
            simulate_dynamic_multi_batch(bad, [])

    def test_rejects_non_list_batches(self):
        state = self._valid_state()
        for bad in (None, {}, "batches", 1, True):
            with self.assertRaises(TypeError):
                simulate_dynamic_multi_batch(state, bad)

    def test_rejects_bad_config(self):
        state = self._valid_state()
        for bad in ("config", 1, {}, []):
            with self.assertRaises(TypeError):
                simulate_dynamic_multi_batch(state, [], config=bad)

    def test_rejects_non_bool_allow_storage_reactivation(self):
        state = self._valid_state()
        for bad in (1, "yes", None, []):
            with self.assertRaises(TypeError):
                simulate_dynamic_multi_batch(state, [], allow_storage_reactivation=bad)

    def test_rejects_non_callable_accessibility_resolver(self):
        state = self._valid_state()
        for bad in (1, "resolver", {}, []):
            with self.assertRaises(TypeError):
                simulate_dynamic_multi_batch(state, [], accessibility_resolver=bad)

    def test_valid_synthetic_path_is_advisory_and_unmutated(self):
        state = self._valid_state()
        original_board = copy.deepcopy(state.board)
        original_ammo = state.shooters["S1"].ammo
        result = simulate_dynamic_multi_batch(
            state,
            [{"groups": ["S1"]}],
            config=SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4),
        )
        # Source unchanged
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)
        self.assertTrue(result.get("source_state_unchanged"))
        self.assertTrue(result.get("source_state_integrity_checked"))
        # Advisory / safety flags remain false
        self.assertFalse(result.get("full_level_complete"))
        self.assertFalse(result.get("live_level_completion_verified"))
        self.assertFalse(result.get("conveyor_timing_calibrated"))
        self.assertFalse(result.get("evidence_verified"))
        self.assertFalse(result.get("live_execution_allowed"))
        self.assertFalse(result.get("gameplay_actions_performed"))
        self.assertFalse(result.get("game_taps_enabled"))
        self.assertFalse(result.get("gameplay_verified"))
        # No claim of live verification
        self.assertIn("limitations", result)


if __name__ == "__main__":
    unittest.main()
