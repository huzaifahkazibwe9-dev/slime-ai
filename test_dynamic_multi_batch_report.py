import unittest
import copy

from game_state import GameState, Shooter
from conveyor_simulator import SimulatorConfig
from dynamic_multi_batch import simulate_dynamic_multi_batch, simulate_dynamic_multi_batch_report


def make_state():
    # Minimal synthetic board for offline unit testing.
    board = [["red", "blue", None]]
    shooters = {
        "A": Shooter(
            id="A", color="red", ammo=1,
            direction="right", x=-1, y=0, accessible=True,
        ),
        "B": Shooter(
            id="B", color="blue", ammo=1,
            direction="left", x=3, y=0, accessible=True,
        ),
    }
    return GameState(board=board, shooters=shooters)


class TestSimulateDynamicMultiBatchReport(unittest.TestCase):
    def setUp(self):
        self.state = make_state()
        self.batches = [{"groups": ["A"]}, {"groups": ["B"]}]
        self.config = SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4)

    def test_valid_synthetic_success(self):
        report = simulate_dynamic_multi_batch_report(
            self.state, self.batches, self.config
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["status"], "SIMULATED")
        self.assertTrue(report["result"]["schedule_valid"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_gamestate(self):
        report = simulate_dynamic_multi_batch_report(
            "not a state", self.batches, self.config
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Expected a GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_list_batches(self):
        report = simulate_dynamic_multi_batch_report(
            self.state, "not a list", self.config
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("batches must be a list", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_bad_config(self):
        report = simulate_dynamic_multi_batch_report(
            self.state, self.batches, config="not a config"
        )
        self.assertFalse(report["ok"])
        self.assertIn("config must be a SimulatorConfig or None", report["error"])

    def test_typeerror_bad_allow_storage(self):
        report = simulate_dynamic_multi_batch_report(
            self.state, self.batches, self.config, allow_storage_reactivation="yes"
        )
        self.assertFalse(report["ok"])
        self.assertIn("allow_storage_reactivation must be a bool", report["error"])

    def test_typeerror_bad_resolver(self):
        report = simulate_dynamic_multi_batch_report(
            self.state, self.batches, self.config, accessibility_resolver="not callable"
        )
        self.assertFalse(report["ok"])
        self.assertIn("accessibility_resolver must be callable", report["error"])

    def test_valueerror_invalid_state(self):
        bad_state = make_state()
        # Corrupt something that validate checks; for safety we rely on a known path
        # from the function (e.g. via state.validate()).
        invalid = GameState(board=[], shooters={})
        report = simulate_dynamic_multi_batch_report(invalid, self.batches, self.config)
        # If construction succeeds but validate fails, ok=False
        # If construction raises, the test would fail differently; adjust as needed.
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_on_error_and_no_mutation(self):
        original = copy.deepcopy(self.state)
        original_batches = copy.deepcopy(self.batches)
        report = simulate_dynamic_multi_batch_report(None, self.batches, self.config)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # state was not mutated (None case); batches unchanged
        self.assertEqual(self.batches, original_batches)
        # original state object unchanged
        self.assertEqual(self.state.board, original.board)
        self.assertEqual(self.state.shooters, original.shooters)

    def test_empty_batches_success_path(self):
        # Empty batches should still produce a report (success path of underlying)
        report = simulate_dynamic_multi_batch_report(self.state, [], self.config)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertFalse(report["gameplay_verified"])

    def test_reactivation_incomplete_success_ok(self):
        # The incomplete path returns a dict (not raises), so ok=True
        report = simulate_dynamic_multi_batch_report(
            self.state,
            [{"groups": ["A"]}, {"groups": ["B"], "reactivate_groups": ["A"]}],
            self.config,
            allow_storage_reactivation=True,
        )
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["status"], "SIMULATION_INCOMPLETE")
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
