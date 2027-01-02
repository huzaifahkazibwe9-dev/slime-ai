#!/usr/bin/env python3
"""Additional edge-case regressions for multi_batch_candidate_planner.

Fail-closed TypeError on non-GameState, non-int/bool max_candidates, and
non-SimulatorConfig config. ValueError on non-positive max_candidates and
invalid GameState. Pure synthetic valid path leaves inputs unmutated with
evidence_verified=False / live_execution_allowed=False /
gameplay_actions_performed=False / game_taps_enabled=False.
Offline/advisory only. No private fixtures. No gameplay taps enabled.
"""

import copy
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from game_state import GameState
from conveyor_simulator import SimulatorConfig
from multi_batch_candidate_planner import plan_multi_batch_candidates
import main


def _minimal_state():
    state = GameState([[None]])
    state.shooters = {
        "A": SimpleNamespace(group_id="A", accessible=True),
    }
    return state


class MultiBatchCandidatePlannerAdditionalEdgeCases(unittest.TestCase):
    def test_non_gamestate_raises(self):
        for bad in (None, {}, [], "state", 1, True, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    plan_multi_batch_candidates(bad)
                self.assertIn("GameState", str(cm.exception))

    def test_invalid_gamestate_raises_value_error(self):
        state = GameState([[None]])
        with patch.object(GameState, "validate", return_value=["bad board"]):
            with self.assertRaises(ValueError) as cm:
                plan_multi_batch_candidates(state)
            self.assertIn("Invalid GameState", str(cm.exception))

    def test_max_candidates_wrong_type_raises_type_error(self):
        state = _minimal_state()
        with patch.object(GameState, "validate", return_value=[]):
            for bad in (None, 1.5, "10", [], {}, object()):
                with self.subTest(bad=bad):
                    with self.assertRaises(TypeError) as cm:
                        plan_multi_batch_candidates(state, max_candidates=bad)
                    self.assertIn("max_candidates", str(cm.exception))
            # bool is a subclass of int; must still be rejected as TypeError.
            for bad in (True, False):
                with self.subTest(bad=bad):
                    with self.assertRaises(TypeError) as cm:
                        plan_multi_batch_candidates(state, max_candidates=bad)
                    self.assertIn("max_candidates", str(cm.exception))

    def test_max_candidates_non_positive_raises_value_error(self):
        state = _minimal_state()
        with patch.object(GameState, "validate", return_value=[]):
            for bad in (0, -1, -100):
                with self.subTest(bad=bad):
                    with self.assertRaises(ValueError) as cm:
                        plan_multi_batch_candidates(state, max_candidates=bad)
                    self.assertIn("max_candidates", str(cm.exception))

    def test_invalid_config_type_raises(self):
        state = _minimal_state()
        with patch.object(GameState, "validate", return_value=[]):
            for bad in ("not-config", 1, [], {}, object(), True):
                with self.subTest(bad=type(bad).__name__):
                    with self.assertRaises(TypeError) as cm:
                        plan_multi_batch_candidates(state, config=bad)
                    self.assertIn("SimulatorConfig", str(cm.exception))

    def test_valid_synthetic_path_unmutated_and_advisory(self):
        state = _minimal_state()
        original = copy.deepcopy(state.board)
        with patch.object(GameState, "validate", return_value=[]):
            # Avoid real simulation side effects; empty groups path is enough.
            state.shooters = {}
            result = plan_multi_batch_candidates(state)

        self.assertEqual(result["status"], "NO_ACCESSIBLE_GROUPS")
        self.assertFalse(result["evidence_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertTrue(result["source_state_unchanged"])
        self.assertEqual(state.board, original)
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))

    def test_none_config_defaults_safely(self):
        state = GameState([[None]])
        with patch.object(GameState, "validate", return_value=[]):
            result = plan_multi_batch_candidates(state, config=None)
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["evidence_verified"])


if __name__ == "__main__":
    unittest.main()
