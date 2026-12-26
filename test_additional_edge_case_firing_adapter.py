#!/usr/bin/env python3
"""Additional edge-case regressions for firing_adapter.evaluate_lane_target.

Fail-closed TypeError/ValueError on non-GameState, non-str / empty /
whitespace simulator_direction, non-int/bool lane, out-of-range lane,
and bad shooter_colour (propagated from evaluator). Pure synthetic valid
path leaves source state unmutated, sets explicit advisory flags
(game_taps_enabled=False, gameplay_verified=False, live_execution_allowed=False),
and makes no verification claims. GAME_TAPS_ENABLED remains False.
Offline/advisory only. No private fixtures. No gameplay taps.
"""

import unittest
import copy

from game_state import GameState
from firing_adapter import evaluate_lane_target
import main


def make_state(height=35, width=35, fills=None):
    board = [[None] * width for _ in range(height)]
    if fills:
        for (x, y), colour in fills.items():
            board[y][x] = colour
    return GameState(board)


class AdditionalEdgeCaseFiringAdapter(unittest.TestCase):
    def test_rejects_non_gamestate(self):
        for bad in (None, {}, "state", 1, True, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    evaluate_lane_target(bad, "top_down", 0)

    def test_rejects_bad_direction(self):
        state = make_state()
        for bad in (None, 1, True, [], {}, 1.5):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    evaluate_lane_target(state, bad, 0)
        for bad in ("", "   ", "\t", "top-down", "TOP_DOWN", "diagonal"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    evaluate_lane_target(state, bad, 0)

    def test_rejects_bad_lane(self):
        state = make_state()
        for bad in (None, "0", 1.5, True, False, [], {}):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    evaluate_lane_target(state, "top_down", bad)
        with self.assertRaises(ValueError):
            evaluate_lane_target(state, "top_down", -1)
        with self.assertRaises(ValueError):
            evaluate_lane_target(state, "top_down", 35)
        with self.assertRaises(ValueError):
            evaluate_lane_target(state, "left_right", 35)

    def test_rejects_bad_shooter_colour(self):
        state = make_state(fills={(0, 0): "cyan"})
        for bad in (True, False, 1, 1.5, [], {}, "", "   ", "\t"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    evaluate_lane_target(state, "top_down", 0, bad)

    def test_valid_path_unmutated_advisory_only(self):
        fills = {(4, 0): "cyan", (5, 1): "white"}
        state = make_state(fills=fills)
        original_board = copy.deepcopy(state.board)
        result = evaluate_lane_target(state, "top_down", 4, "cyan")
        self.assertEqual(state.board, original_board)
        self.assertEqual(result["status"], "MATCH")
        self.assertEqual(result["cell"], (4, 0))
        self.assertEqual(result["simulator_direction"], "top_down")
        self.assertEqual(result["lane"], 4)
        self.assertEqual(result["entry_cell"], (4, 0))
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_empty_lane_advisory_only(self):
        state = make_state()
        original_board = copy.deepcopy(state.board)
        result = evaluate_lane_target(state, "bottom_up", 10)
        self.assertEqual(state.board, original_board)
        self.assertEqual(result["status"], "NO_TARGET")
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_none_shooter_colour_accepted(self):
        state = make_state(fills={(0, 7): "red"})
        result = evaluate_lane_target(state, "left_right", 7, None)
        self.assertIn(result["status"], ("TARGET_FOUND_COLOUR_UNVERIFIED", "MATCH", "NO_TARGET"))
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
