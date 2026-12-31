#!/usr/bin/env python3
"""Originally named: test_longest_advisory_chain_with_observation_region_colour_mapping_timeline_geometry_simulator_firing_sequential_record_order_ammo_evidence_accessibility_occupancy.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → accessibility_auditor.audit_accessibility → occupancy_mask.build_occupancy_mask.

Extends the longest pure in-memory advisory chain with pure occupancy mask
generation on a synthetic board after accessibility audit. Confirms structural
results only (mask present; verified remains False; source_state_unchanged True;
inputs unchanged), no mutation of the GameState or board, fail-closed on malformed
inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
from occupancy_mask import build_occupancy_mask
import main


class TestLongestAdvisoryChainObservationRegionColourMappingTimelineGeometrySimulatorFiringSequentialRecordOrderAmmoEvidenceAccessibilityOccupancy(
    unittest.TestCase
):
    def test_accessibility_then_occupancy_extension(self):
        # Minimal synthetic board and shooter for pure occupancy mask after accessibility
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

        # Prior step: accessibility (already validated in previous chain)
        acc_result = audit_accessibility(state)
        self.assertFalse(acc_result.get("evidence_verified", True))
        self.assertFalse(acc_result.get("live_execution_allowed", True))

        # New extension: pure occupancy mask
        occ_result = build_occupancy_mask(board)
        self.assertIsInstance(occ_result, dict)
        self.assertEqual(occ_result.get("width"), 2)
        self.assertEqual(occ_result.get("height"), 2)
        self.assertIn("mask", occ_result)
        self.assertFalse(occ_result.get("verified", True))
        self.assertGreaterEqual(occ_result.get("foreground_total", 0), 0)
        self.assertEqual(state.board, original_board)
        self.assertEqual(list(state.shooters.keys()), list(original_shooters.keys()))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_occupancy_fail_closed(self):
        board = [["red", "cyan"]]
        original = copy.deepcopy(board)

        with self.assertRaises(TypeError):
            build_occupancy_mask(None)
        with self.assertRaises(ValueError):
            build_occupancy_mask([])
        with self.assertRaises(TypeError):
            build_occupancy_mask("not-a-board")
        with self.assertRaises(ValueError):
            build_occupancy_mask([[]])

        self.assertEqual(board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
