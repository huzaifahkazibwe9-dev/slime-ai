#!/usr/bin/env python3
"""Additional edge-case regressions for evolving_board_planner.plan_evolving_board.

Pure offline synthetic tests. No private fixtures, no gameplay taps, no claims of verification.
"""

import copy
import unittest

from game_state import GameState, Shooter
from evolving_board_planner import plan_evolving_board
import main


class AdditionalEvolvingBoardPlannerEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState(
            board=[["red", "blue"]],
            shooters={
                "A": Shooter("A", "red", 1, "right", -1, 0, accessible=True),
            },
        )
        self.state_orig = copy.deepcopy(self.state)

    def test_valid_synthetic_plan_advisory(self):
        report = plan_evolving_board(self.state, max_nodes=10, beam_width=5)
        self.assertIn("status", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["full_level_complete"])
        # Inputs not mutated
        self.assertEqual(self.state, self.state_orig)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_non_gamestate(self):
        for bad in (None, "state", 42, {}, [], True):
            with self.assertRaises(TypeError):
                plan_evolving_board(bad)

    def test_rejects_invalid_gamestate(self):
        bad_state = GameState(board=[], shooters={})
        with self.assertRaises(ValueError):
            plan_evolving_board(bad_state)

    def test_rejects_non_callable_resolver(self):
        for bad in (None, "func", 42, {}, []):
            # None is allowed (means no resolver)
            if bad is None:
                report = plan_evolving_board(self.state, accessibility_resolver=None)
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["gameplay_verified"])
                continue
            with self.assertRaises(TypeError):
                plan_evolving_board(self.state, accessibility_resolver=bad)

    def test_rejects_invalid_limit_types_and_values(self):
        for bad in ("10", 1.5, True, False, [], {}):
            with self.assertRaises(TypeError):
                plan_evolving_board(self.state, max_nodes=bad)
            with self.assertRaises(TypeError):
                plan_evolving_board(self.state, beam_width=bad)
            with self.assertRaises(TypeError):
                plan_evolving_board(self.state, max_depth=bad)

        with self.assertRaises(ValueError):
            plan_evolving_board(self.state, max_nodes=0)
        with self.assertRaises(ValueError):
            plan_evolving_board(self.state, beam_width=-5)
        with self.assertRaises(ValueError):
            plan_evolving_board(self.state, max_depth=0)

        # Valid None max_depth is accepted
        report = plan_evolving_board(self.state, max_depth=None)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_resolver_returning_non_iterable_fails_closed(self):
        def bad_resolver(s):
            return 42  # not iterable of ids

        with self.assertRaises(TypeError):
            plan_evolving_board(
                self.state, accessibility_resolver=bad_resolver, max_nodes=5
            )
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_inputs_not_mutated_on_error_paths(self):
        orig = copy.deepcopy(self.state)
        with self.assertRaises(TypeError):
            plan_evolving_board("not-a-state")
        self.assertEqual(self.state, orig)

        with self.assertRaises(TypeError):
            plan_evolving_board(self.state, max_nodes="bad")
        self.assertEqual(self.state, orig)


if __name__ == "__main__":
    unittest.main()
