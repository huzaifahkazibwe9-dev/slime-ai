"""Tests for GameState.height_report and width_report advisory wrappers.

Synthetic offline only. No private fixtures. Safety flags remain false.
"""

import unittest
from game_state import GameState, Shooter


def make_state(rows=3, cols=4):
    board = [["red"] * cols for _ in range(rows)]
    return GameState(
        board=board,
        shooters={"s1": Shooter(id="s1", color="red", ammo=5, direction="up")},
    )


class GameStateDimensionReportTests(unittest.TestCase):
    def test_height_report_success(self):
        state = make_state(rows=5, cols=3)
        report = state.height_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 5)
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_width_report_success(self):
        state = make_state(rows=2, cols=7)
        report = state.width_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 7)
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_board_reports(self):
        state = GameState(board=[], shooters={})
        h = state.height_report()
        w = state.width_report()
        self.assertTrue(h["ok"])
        self.assertEqual(h["result"], 0)
        self.assertTrue(w["ok"])
        self.assertEqual(w["result"], 0)
        self.assertFalse(h["game_taps_enabled"])
        self.assertFalse(w["gameplay_verified"])

    def test_reports_do_not_mutate_state(self):
        state = make_state()
        original_board = [row[:] for row in state.board]
        state.height_report()
        state.width_report()
        self.assertEqual(state.board, original_board)
        self.assertEqual(len(state.shooters), 1)

    def test_safety_flags_always_false_on_success(self):
        state = make_state()
        for report in (state.height_report(), state.width_report()):
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
