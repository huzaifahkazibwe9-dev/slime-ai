#!/usr/bin/env python3
"""Unit tests for firing_adapter report wrapper.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, and no mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from game_state import GameState
from firing_adapter import evaluate_lane_target_report


def make_state(height=35, width=35, fills=None):
    board = [[None] * width for _ in range(height)]
    if fills:
        for (x, y), colour in fills.items():
            board[y][x] = colour
    return GameState(board)


class FiringAdapterReportTests(unittest.TestCase):
    def test_valid_lane_target_report(self):
        state = make_state(fills={(4, 0): "cyan"})
        original_board = copy.deepcopy(state.board)
        report = evaluate_lane_target_report(state, "top_down", 4, "cyan")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["status"], "MATCH")
        self.assertEqual(report["result"]["cell"], (4, 0))
        self.assertEqual(report["result"]["simulator_direction"], "top_down")
        self.assertEqual(report["result"]["lane"], 4)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation of board
        self.assertEqual(state.board, original_board)

    def test_type_error_bad_state(self):
        report = evaluate_lane_target_report("not a state", "top_down", 4, "cyan")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_bad_direction(self):
        state = make_state()
        report = evaluate_lane_target_report(state, 123, 4, "cyan")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_unknown_direction(self):
        state = make_state()
        report = evaluate_lane_target_report(state, "diagonal", 4, "cyan")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Unsupported", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_bad_lane(self):
        state = make_state()
        report = evaluate_lane_target_report(state, "top_down", "4", "cyan")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("integer", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_lane_out_of_range(self):
        state = make_state()
        report = evaluate_lane_target_report(state, "top_down", 100, "cyan")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Lane must be", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_lane_success(self):
        state = make_state()
        report = evaluate_lane_target_report(state, "top_down", 0, "cyan")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["status"], "NO_TARGET")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
