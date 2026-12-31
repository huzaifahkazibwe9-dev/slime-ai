"""Unit tests for firing_evaluator.evaluate_firing_target_report wrapper."""

import unittest

from game_state import GameState
from firing_evaluator import evaluate_firing_target_report


def _board(rows):
    return GameState(board=rows)


class EvaluateFiringTargetReportTests(unittest.TestCase):
    def test_valid_match_success(self):
        state = _board([["red"]])
        report = evaluate_firing_target_report(state, (0, 0), "right", "red")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"]["found"])
        self.assertEqual(report["result"]["status"], "MATCH")
        self.assertTrue(report["result"]["colour_match"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_no_target_success(self):
        state = _board([[None, None]])
        report = evaluate_firing_target_report(state, (0, 0), "right")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["result"]["found"])
        self.assertEqual(report["result"]["status"], "NO_TARGET")
        self.assertFalse(report["game_taps_enabled"])

    def test_invalid_state_type_error(self):
        report = evaluate_firing_target_report("not a state", (0, 0), "right")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_bad_entry_cell_type_error(self):
        state = _board([["red"]])
        report = evaluate_firing_target_report(state, "bad", "right")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("pair of integers", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_unsupported_direction_value_error(self):
        state = _board([["red"]])
        report = evaluate_firing_target_report(state, (0, 0), "diagonal")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Unsupported direction", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_bad_shooter_colour_type_error(self):
        state = _board([["red"]])
        report = evaluate_firing_target_report(state, (0, 0), "right", 42)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty string", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_on_error_and_success(self):
        state = _board([["blue"]])
        ok_report = evaluate_firing_target_report(state, (0, 0), "right", "blue")
        bad_report = evaluate_firing_target_report(None, (0, 0), "right")
        for report in (ok_report, bad_report):
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        state = _board([["green", None]])
        original_board = [row[:] for row in state.board] if hasattr(state, "board") else None
        entry = (0, 0)
        direction = "right"
        colour = "green"
        report = evaluate_firing_target_report(state, entry, direction, colour)
        self.assertTrue(report["ok"])
        self.assertEqual(entry, (0, 0))
        self.assertEqual(direction, "right")
        self.assertEqual(colour, "green")
        # State board unchanged
        if original_board is not None:
            self.assertEqual(state.board, original_board)


if __name__ == "__main__":
    unittest.main()
