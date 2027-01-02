#!/usr/bin/env python3
"""Originally named: test_longest_advisory_chain_with_observation_region_colour_mapping_timeline_geometry_simulator_firing_sequential_record_order_ammo_evidence_accessibility_occupancy_vision_rgb.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → occupancy_mask.build_occupancy_mask → vision_validator.audit_data
→ rgb_transition_audit.audit_rgb.

Extends the longest pure in-memory advisory chain with pure RGB transition
audit on two synthetic board+RGB dicts after vision data audit. Confirms
structural results only (status present; visual_transition_verified and
tile_removals_verified remain False; inputs unchanged), no mutation of the
GameState or data, fail-closed on malformed inputs, and GAME_TAPS_ENABLED
remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
from occupancy_mask import build_occupancy_mask
from vision_validator import audit_data
from rgb_transition_audit import audit_rgb
import main


class TestLongestAdvisoryChainObservationRegionColourMappingTimelineGeometrySimulatorFiringSequentialRecordOrderAmmoEvidenceAccessibilityOccupancyVisionRgb(
    unittest.TestCase
):
    def test_vision_then_rgb_transition_extension(self):
        # Minimal synthetic board and shooter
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

        # Prior steps (structural confirmation)
        acc_result = audit_accessibility(state)
        self.assertFalse(acc_result.get("evidence_verified", True))
        self.assertFalse(acc_result.get("live_execution_allowed", True))

        occ_result = build_occupancy_mask(board)
        self.assertIsInstance(occ_result, dict)
        self.assertFalse(occ_result.get("verified", True))

        rgb_grid = [
            [[255, 0, 0], [0, 255, 255]],
            [[255, 0, 0], [0, 255, 255]],
        ]
        synthetic_data = {
            "board": board,
            "raw_rgb": rgb_grid,
            "grid_size": [2, 2],
            "counts": {"red": 2, "cyan": 2},
            "occupancy": {},
            "image_size": [100, 100],
            "bounds": {"x": 0, "y": 0, "w": 100, "h": 100},
        }
        original_data = copy.deepcopy(synthetic_data)

        vision_result = audit_data(synthetic_data)
        self.assertIsInstance(vision_result, dict)
        self.assertFalse(vision_result.get("vision_classification_verified", True))
        self.assertFalse(vision_result.get("gameplay_taps_enabled", True))

        # New extension: pure RGB transition audit (identical → no change)
        previous = copy.deepcopy(synthetic_data)
        current = copy.deepcopy(synthetic_data)
        original_previous = copy.deepcopy(previous)
        original_current = copy.deepcopy(current)

        rgb_result = audit_rgb(previous, current)
        self.assertIsInstance(rgb_result, dict)
        self.assertEqual(rgb_result.get("status"), "NO_SIGNIFICANT_RGB_CHANGE")
        self.assertEqual(rgb_result.get("changed_cells"), 0)
        self.assertFalse(rgb_result.get("visual_transition_verified", True))
        self.assertFalse(rgb_result.get("tile_removals_verified", True))
        self.assertFalse(rgb_result.get("game_taps_enabled", True))

        self.assertEqual(state.board, original_board)
        self.assertEqual(list(state.shooters.keys()), list(original_shooters.keys()))
        self.assertEqual(synthetic_data, original_data)
        self.assertEqual(previous, original_previous)
        self.assertEqual(current, original_current)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rgb_transition_fail_closed(self):
        good = {
            "raw_rgb": [[[255, 0, 0]]],
            "grid_size": [1, 1],
            "image_size": [10, 10],
            "bounds": {},
        }
        original = copy.deepcopy(good)

        with self.assertRaises(TypeError):
            audit_rgb(None, good)
        with self.assertRaises(TypeError):
            audit_rgb(good, "not-a-dict")
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(good)
            bad["grid_size"] = [2, 2]
            audit_rgb(good, bad)

        self.assertEqual(good, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
