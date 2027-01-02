"""Unit tests for firing_evaluator.trace_firing_path_report wrapper."""

import unittest

from game_state import GameState
from firing_evaluator import trace_firing_path_report, trace_firing_path


def _board(rows):
    return GameState(board=rows)


class TraceFiringPathReportTests(unittest.TestCase):
    def test_immediate_hit_success(self):
        state = _board([["red"]])
        report = trace_firing_path_report(state, (0, 0), "right")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"]["found"])
        self.assertEqual(report["result"]["cell"], (0, 0))
        self.assertEqual(report["result"]["colour"], "red")
        self.assertEqual(report["result"]["distance"], 0)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_target_success(self):
        state = _board([[None, None]])
        report = trace_firing_path_report(state, (0, 0), "right")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["result"]["found"])
        self.assertIsNone(report["result"]["cell"])
        self.assertFalse(report["game_taps_enabled"])

    def test_hit_after_empty_cells(self):
        state = _board([[None, None, "blue"]])
        report = trace_firing_path_report(state, (0, 0), "right")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["cell"], (2, 0))
        self.assertEqual(report["result"]["colour"], "blue")
        self.assertEqual(report["result"]["distance"], 2)

    def test_contract_preservation(self):
        state = _board([["green", None]])
        direct = trace_firing_path(state, (0, 0), "right")
        report = trace_firing_path_report(state, (0, 0), "right")
        self.assertEqual(report["result"], direct)

    def test_invalid_state_type_error(self):
        report = trace_firing_path_report("not a state", (0, 0), "right")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_bad_entry_cell_type_error(self):
        state = _board([["red"]])
        report = trace_firing_path_report(state, "bad", "right")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("pair of integers", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_bad_entry_cell_bool_type_error(self):
        state = _board([["red"]])
        report = trace_firing_path_report(state, (True, 0), "right")
        self.assertFalse(report["ok"])
        self.assertIn("pair of integers", report["error"])

    def test_unsupported_direction_value_error(self):
        state = _board([["red"]])
        report = trace_firing_path_report(state, (0, 0), "diagonal")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Unsupported direction", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_flags_on_error_and_success(self):
        state = _board([["blue"]])
        ok_report = trace_firing_path_report(state, (0, 0), "right")
        bad_report = trace_firing_path_report(None, (0, 0), "right")
        for report in (ok_report, bad_report):
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        state = _board([["green", None]])
        original_board = [row[:] for row in state.board]
        entry = (0, 0)
        direction = "right"
        _ = trace_firing_path_report(state, entry, direction)
        self.assertEqual(state.board, original_board)
        self.assertEqual(entry, (0, 0))
        self.assertEqual(direction, "right")


if __name__ == "__main__":
    unittest.main()
