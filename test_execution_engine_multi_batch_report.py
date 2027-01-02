"""Synthetic offline unit tests for the non-breaking
run_multi_batch_schedule_report wrapper.

Never enables gameplay taps. Offline/advisory only.
"""
import unittest

from execution_engine import run_multi_batch_schedule_report
from game_state import GameState


class TestRunMultiBatchScheduleReport(unittest.TestCase):
    def _assert_common_safety(self, report):
        self.assertIsInstance(report, dict)
        self.assertIn("ok", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_success_empty_batches(self):
        state = GameState(board=[[None]], shooters={})
        report = run_multi_batch_schedule_report(state, batches=[])
        self._assert_common_safety(report)
        self.assertTrue(report["ok"])
        self.assertIsInstance(report["result"], dict)
        self.assertIsNone(report["error"])
        # Underlying guarantees source unchanged
        self.assertTrue(report["result"].get("source_state_unchanged", False))

    def test_failure_bad_state(self):
        report = run_multi_batch_schedule_report("not-a-state", batches=[])
        self._assert_common_safety(report)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsNotNone(report["error"])

    def test_failure_bad_batches(self):
        state = GameState(board=[[None]], shooters={})
        report = run_multi_batch_schedule_report(state, batches="not-a-list")
        self._assert_common_safety(report)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsNotNone(report["error"])

    def test_no_mutation_of_inputs(self):
        state = GameState(board=[[None, "red"]], shooters={})
        original_board = [row[:] for row in state.board]
        report = run_multi_batch_schedule_report(state, batches=[])
        self.assertEqual(state.board, original_board)
        self._assert_common_safety(report)


if __name__ == "__main__":
    unittest.main()
