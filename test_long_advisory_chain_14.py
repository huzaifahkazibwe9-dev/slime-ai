#!/usr/bin/env python3
"""Originally named: test_longest_advisory_chain_with_observation_region_colour_mapping_timeline_geometry_simulator_firing_sequential_record_order_ammo_evidence_accessibility_occupancy_vision.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → accessibility_auditor.audit_accessibility → occupancy_mask.build_occupancy_mask
→ vision_validator.audit_data.

Extends the longest pure in-memory advisory chain with pure vision data audit
on a synthetic board + RGB grid after occupancy mask generation. Confirms
structural results only (passed/errors present; vision_classification_verified
and gameplay flags remain False; inputs unchanged), no mutation of the
GameState or board, fail-closed on malformed inputs, and GAME_TAPS_ENABLED
remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
from occupancy_mask import build_occupancy_mask
from vision_validator import audit_data, classify_rgb
import main


class TestLongestAdvisoryChainObservationRegionColourMappingTimelineGeometrySimulatorFiringSequentialRecordOrderAmmoEvidenceAccessibilityOccupancyVision(
    unittest.TestCase
):
    def test_occupancy_then_vision_extension(self):
        # Minimal synthetic board and shooter for pure vision audit after occupancy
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

        # Prior step: pure occupancy mask
        occ_result = build_occupancy_mask(board)
        self.assertIsInstance(occ_result, dict)
        self.assertFalse(occ_result.get("verified", True))

        # New extension: pure vision data audit on synthetic RGB that matches labels
        # red ≈ [255, 0, 0], cyan ≈ [0, 255, 255]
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
        }
        original_data = copy.deepcopy(synthetic_data)

        vision_result = audit_data(synthetic_data)
        self.assertIsInstance(vision_result, dict)
        self.assertIn("passed", vision_result)
        self.assertEqual(vision_result.get("grid_size"), [2, 2])
        self.assertEqual(vision_result.get("valid_rgb_samples"), 4)
        self.assertFalse(vision_result.get("vision_classification_verified", True))
        self.assertFalse(vision_result.get("gameplay_colour_mapping_verified", True))
        self.assertFalse(vision_result.get("gameplay_taps_enabled", True))
        # Confirm classification consistency for the synthetic samples
        self.assertEqual(classify_rgb([255, 0, 0]), "red")
        self.assertEqual(classify_rgb([0, 255, 255]), "cyan")

        self.assertEqual(state.board, original_board)
        self.assertEqual(list(state.shooters.keys()), list(original_shooters.keys()))
        self.assertEqual(synthetic_data, original_data)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_vision_fail_closed(self):
        board = [["red", "cyan"]]
        original = copy.deepcopy(board)

        with self.assertRaises(TypeError):
            audit_data(None)
        with self.assertRaises(TypeError):
            audit_data("not-a-dict")
        with self.assertRaises(TypeError):
            classify_rgb(None)
        with self.assertRaises(ValueError):
            classify_rgb([255, 0])  # wrong length

        self.assertEqual(board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
