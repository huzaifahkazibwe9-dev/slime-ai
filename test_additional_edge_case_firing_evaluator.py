#!/usr/bin/env python3
"""Additional edge-case regressions for firing_evaluator pure offline path evaluation.

Fail-closed TypeError/ValueError on malformed inputs. Pure synthetic valid path
leaves source GameState unmutated and sets explicit advisory flags
(gameplay_verified=False, game_taps_enabled=False, live_execution_allowed=False,
gameplay_actions_performed=False). No private fixtures. Offline/advisory only.
GAME_TAPS_ENABLED remains False.
"""

import copy
import unittest

from game_state import GameState
from firing_evaluator import trace_firing_path, evaluate_firing_target


def _tiny_state():
    return GameState(
        board=[
            ["red", None],
            [None, "blue"],
        ]
    )


class AdditionalEdgeCaseFiringEvaluatorTests(unittest.TestCase):
    def test_trace_rejects_non_gamestate(self):
        with self.assertRaises(TypeError):
            trace_firing_path("not-a-state", (0, 0), "right")
        with self.assertRaises(TypeError):
            trace_firing_path(None, (0, 0), "right")
        with self.assertRaises(TypeError):
            trace_firing_path({}, (0, 0), "right")

    def test_trace_rejects_bad_direction(self):
        state = _tiny_state()
        for bad in (None, "", " ", "diagonal", 1, True, False, ["right"]):
            with self.assertRaises((TypeError, ValueError)):
                trace_firing_path(state, (0, 0), bad)

    def test_trace_rejects_bad_entry_cell(self):
        state = _tiny_state()
        for bad in (None, (0,), (0, 0, 0), "0,0", [0, 0.5], (True, 0), (0, False), (None, 0)):
            with self.assertRaises(TypeError):
                trace_firing_path(state, bad, "right")

    def test_evaluate_rejects_non_gamestate(self):
        with self.assertRaises(TypeError):
            evaluate_firing_target("bad", (0, 0), "right")
        with self.assertRaises(TypeError):
            evaluate_firing_target(None, (0, 0), "right", "red")

    def test_evaluate_rejects_bad_shooter_colour(self):
        state = _tiny_state()
        for bad in ("", "   ", True, False, 1, [], {}):
            with self.assertRaises(TypeError):
                evaluate_firing_target(state, (0, 0), "right", bad)

    def test_pure_synthetic_valid_path_unmutated_with_advisory_flags(self):
        state = _tiny_state()
        original_board = copy.deepcopy(state.board)
        original_shooters = copy.deepcopy(state.shooters)

        # Trace
        traced = trace_firing_path(state, (0, 0), "right")
        self.assertTrue(traced["found"])
        self.assertEqual(traced["colour"], "red")
        self.assertFalse(traced["gameplay_verified"])
        self.assertFalse(traced["game_taps_enabled"])
        self.assertFalse(traced["live_execution_allowed"])
        self.assertFalse(traced["gameplay_actions_performed"])
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters, original_shooters)

        # Evaluate match
        evaluated = evaluate_firing_target(state, (0, 0), "right", "red")
        self.assertEqual(evaluated["status"], "MATCH")
        self.assertTrue(evaluated["colour_match"])
        self.assertFalse(evaluated["gameplay_verified"])
        self.assertFalse(evaluated["game_taps_enabled"])
        self.assertFalse(evaluated["live_execution_allowed"])
        self.assertFalse(evaluated["gameplay_actions_performed"])
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters, original_shooters)

        # Evaluate no target
        no_target = evaluate_firing_target(state, (1, 0), "up", "red")
        self.assertEqual(no_target["status"], "NO_TARGET")
        self.assertFalse(no_target["found"])
        self.assertFalse(no_target["gameplay_verified"])
        self.assertFalse(no_target["game_taps_enabled"])
        self.assertEqual(state.board, original_board)

        # Evaluate different colour (entry that first hits blue)
        blocked = evaluate_firing_target(state, (0, 1), "right", "red")
        self.assertEqual(blocked["status"], "BLOCKED_BY_DIFFERENT_COLOUR")
        self.assertFalse(blocked["colour_match"])
        self.assertEqual(blocked["colour"], "blue")
        self.assertFalse(blocked["gameplay_verified"])
        self.assertFalse(blocked["game_taps_enabled"])
        self.assertEqual(state.board, original_board)

    def test_empty_board_advisory(self):
        state = GameState(board=[[None, None], [None, None]])
        result = evaluate_firing_target(state, (0, 0), "right")
        self.assertEqual(result["status"], "NO_TARGET")
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])


if __name__ == "__main__":
    unittest.main()
