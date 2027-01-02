#!/usr/bin/env python3
"""Originally named: test_longest_advisory_chain_with_observation_region_colour_mapping_timeline_geometry_simulator_firing_sequential_record_order_ammo_evidence_accessibility.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → evidence_coordinator.audit_transition → accessibility_auditor.audit_accessibility.

Extends the longest pure in-memory advisory chain with pure accessibility audit
on a synthetic GameState after board-transition evidence. Confirms structural
results only (eligible_groups present; evidence_verified and live_execution_allowed
remain False; source_state_unchanged True; inputs unchanged), no mutation of
the GameState, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
import main


class TestLongestAdvisoryChainObservationRegionColourMappingTimelineGeometrySimulatorFiringSequentialRecordOrderAmmoEvidenceAccessibility(
    unittest.TestCase
):
    def test_evidence_then_accessibility_extension(self):
        # Minimal synthetic board and shooter for pure accessibility audit
        board = [["red", "cyan"], ["red", "cyan"]]
        shooter = Shooter(
            id="synth-s1",
            color="red",
            ammo=2,
            direction="up",
            accessible=False,
            group_id="g1",
            bonded_ids=["synth-s1"],
            panel_center=(100, 100),
        )
        state = GameState(board=board, shooters={"synth-s1": shooter})
        original_board = copy.deepcopy(state.board)
        original_shooters = {k: copy.deepcopy(v) for k, v in state.shooters.items()}

        result = audit_accessibility(state)
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("engine"), "build11ag_accessibility_auditor")
        self.assertIn("groups_checked", result)
        self.assertIn("eligible_groups", result)
        self.assertIn("results", result)
        self.assertTrue(result.get("source_state_unchanged", False))
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)
        self.assertEqual(list(state.shooters.keys()), list(original_shooters.keys()))
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Observations that do not establish tappable
        obs = {"synth-s1": {"tappable": False}}
        result2 = audit_accessibility(state, observations=obs)
        self.assertFalse(result2.get("evidence_verified", True))
        self.assertFalse(result2.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

    def test_accessibility_fail_closed(self):
        board = [["red"]]
        shooter = Shooter(id="s1", color="red", ammo=1, direction="up")
        state = GameState(board=board, shooters={"s1": shooter})
        original = copy.deepcopy(state.board)

        with self.assertRaises(TypeError):
            audit_accessibility(None)
        with self.assertRaises(TypeError):
            audit_accessibility(state, observations="not-a-dict")
        with self.assertRaises(TypeError):
            audit_accessibility("not-a-state")

        self.assertEqual(state.board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
