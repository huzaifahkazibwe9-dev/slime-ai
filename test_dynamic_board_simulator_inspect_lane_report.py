"""Tests for dynamic_board_simulator.inspect_lane_report advisory wrapper.

Synthetic offline only. No private fixtures. Safety flags remain false.
"""

import unittest
from game_state import GameState, Shooter
from dynamic_board_simulator import inspect_lane, inspect_lane_report


def make_state():
    board = [
        ["red", "red", None],
        [None, "red", None],
        ["green", None, None],
    ]
    shooters = {
        "s1": Shooter(id="s1", color="red", ammo=5, direction="right", x=0, y=0),
        "s2": Shooter(id="s2", color="blue", ammo=3, direction="down", x=1, y=0),
    }
    return GameState(board=board, shooters=shooters)


class InspectLaneReportTests(unittest.TestCase):
    def test_inspect_lane_report_success_exposed(self):
        state = make_state()
        report = inspect_lane_report(state, "s1")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["status"], "EXPOSED_MATCHING_PIXEL")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_inspect_lane_report_success_blocked(self):
        state = make_state()
        report = inspect_lane_report(state, "s2")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["status"], "BLOCKED_BY_DIFFERENT_COLOUR")
        self.assertFalse(report["gameplay_verified"])

    def test_inspect_lane_report_unknown_shooter(self):
        state = make_state()
        report = inspect_lane_report(state, "missing")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Unknown shooter", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_inspect_lane_report_invalid_state(self):
        report = inspect_lane_report(None, "s1")
        self.assertFalse(report["ok"])
        self.assertIn("Expected a GameState", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_inspect_lane_report_does_not_mutate(self):
        state = make_state()
        original_board = [row[:] for row in state.board]
        inspect_lane_report(state, "s1")
        self.assertEqual(state.board, original_board)

    def test_underlying_contract_unchanged(self):
        state = make_state()
        direct = inspect_lane(state, "s1")
        reported = inspect_lane_report(state, "s1")
        self.assertEqual(direct, reported["result"])


if __name__ == "__main__":
    unittest.main()
