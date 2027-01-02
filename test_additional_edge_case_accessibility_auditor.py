#!/usr/bin/env python3
"""Additional synthetic offline edge-case regressions for accessibility_auditor.audit_accessibility.

Fail-closed TypeError on non-GameState / non-dict observations.
Valid pure synthetic path leaves inputs unmutated, reports evidence_verified=False / live_execution_allowed=False / game_taps_enabled=False, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures. No gameplay taps enabled.
"""

import copy
import unittest

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
import main


def _minimal_state():
    shooters = {
        "S1": Shooter(
            id="S1", color="red", ammo=3, accessible=True,
            panel_center=(50, 50),
        ),
    }
    return GameState(board=[[None]], shooters=shooters)


class AdditionalAccessibilityAuditorEdgeCaseTests(unittest.TestCase):
    def test_non_gamestate_raises_typeerror(self):
        for bad in (None, {}, [], "state", 42, True):
            with self.assertRaises(TypeError):
                audit_accessibility(bad)

    def test_non_dict_observations_raises_typeerror(self):
        state = _minimal_state()
        for bad in ([], "obs", 1, True, 0.0):
            with self.assertRaises(TypeError):
                audit_accessibility(state, bad)

    def test_none_observations_accepted_as_empty(self):
        state = _minimal_state()
        report = audit_accessibility(state, None)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["groups_checked"], 1)
        self.assertFalse(report["results"][0]["eligible"])

    def test_empty_shooters_produces_empty_results(self):
        state = GameState(board=[[None]], shooters={})
        report = audit_accessibility(state)
        self.assertEqual(report["groups_checked"], 0)
        self.assertEqual(report["eligible_groups"], 0)
        self.assertEqual(report["results"], [])

    def test_valid_synthetic_path_is_advisory_and_non_mutating(self):
        state = _minimal_state()
        original_board = copy.deepcopy(state.board)
        original_shooters = {k: copy.deepcopy(v) for k, v in state.shooters.items()}
        original_conveyor = list(state.conveyor)
        original_storage = list(state.storage)

        observations = {"S1": {"tappable": True}}
        report = audit_accessibility(state, observations)

        # Advisory flags
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        for item in report["results"]:
            self.assertFalse(item["game_taps_enabled"])

        # Inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.conveyor, original_conveyor)
        self.assertEqual(state.storage, original_storage)
        self.assertEqual(set(state.shooters.keys()), set(original_shooters.keys()))
        for sid in original_shooters:
            self.assertEqual(state.shooters[sid].ammo, original_shooters[sid].ammo)
            self.assertEqual(state.shooters[sid].color, original_shooters[sid].color)

        # Global safety flag
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_bool_tappable_observation_treated_as_unverified(self):
        state = _minimal_state()
        # False or non-True should not enable eligibility
        report = audit_accessibility(state, {"S1": {"tappable": False}})
        self.assertIn("NO_VERIFIED_TAPPABILITY_OBSERVATION", report["results"][0]["reasons"])
        report = audit_accessibility(state, {"S1": {"tappable": 1}})
        self.assertIn("NO_VERIFIED_TAPPABILITY_OBSERVATION", report["results"][0]["reasons"])


if __name__ == "__main__":
    unittest.main()
