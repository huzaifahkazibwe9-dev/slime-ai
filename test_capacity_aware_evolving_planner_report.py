import unittest
from game_state import GameState, Shooter
from conveyor_simulator import SimulatorConfig
from capacity_aware_evolving_planner import (
    plan_capacity_aware_evolving_schedule,
    plan_capacity_aware_evolving_schedule_report,
)


def _state(board=None, colour="red", ammo=5, direction="right", x=-1, y=0, accessible=True):
    if board is None:
        board = [["red", "red"]]
    return GameState(
        board=board,
        shooters={"S1": Shooter("S1", colour, ammo, direction, x, y, accessible=accessible)}
    )


class PlanCapacityAwareEvolvingScheduleReportTests(unittest.TestCase):
    def test_valid_synthetic_succeeds(self):
        state = _state()
        report = plan_capacity_aware_evolving_schedule_report(state)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("status", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_gamestate(self):
        report = plan_capacity_aware_evolving_schedule_report(None)
        self.assertFalse(report["ok"])
        self.assertIn("GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_bad_config(self):
        report = plan_capacity_aware_evolving_schedule_report(_state(), config="not-config")
        self.assertFalse(report["ok"])
        self.assertIn("SimulatorConfig", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_non_callable_resolver(self):
        report = plan_capacity_aware_evolving_schedule_report(
            _state(), accessibility_resolver="not-callable"
        )
        self.assertFalse(report["ok"])
        self.assertIn("callable", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_bad_max_nodes(self):
        report = plan_capacity_aware_evolving_schedule_report(_state(), max_nodes=0)
        self.assertFalse(report["ok"])
        self.assertIn("positive integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_bad_beam_width(self):
        report = plan_capacity_aware_evolving_schedule_report(_state(), beam_width="wide")
        self.assertFalse(report["ok"])
        self.assertIn("positive integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_bad_board_plan(self):
        report = plan_capacity_aware_evolving_schedule_report(_state(), board_plan="not-dict")
        self.assertFalse(report["ok"])
        self.assertIn("dict", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_empty_board_succeeds(self):
        state = _state([[None, None]])
        report = plan_capacity_aware_evolving_schedule_report(state)
        self.assertTrue(report["ok"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_success_and_error(self):
        ok_report = plan_capacity_aware_evolving_schedule_report(_state())
        err_report = plan_capacity_aware_evolving_schedule_report(None)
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
        plan_capacity_aware_evolving_schedule_report(None)
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)
        plan_capacity_aware_evolving_schedule_report(state, max_nodes=-1)
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["S1"].ammo, original_ammo)

    def test_source_state_preserved_on_success(self):
        state = _state()
        original_board = [row[:] for row in state.board]
        report = plan_capacity_aware_evolving_schedule_report(state)
        self.assertTrue(report["ok"])
        self.assertEqual(state.board, original_board)


if __name__ == "__main__":
    unittest.main()
