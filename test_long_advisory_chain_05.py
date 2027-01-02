#!/usr/bin/env python3
"""Originally named: test_longest_advisory_chain_with_observation_region_colour_mapping_timeline_geometry_simulator_firing_sequential_record_order_ammo_evidence_accessibility_occupancy_vision_rgb_edge_board_transition_edge_confidence.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → vision_validator.audit_data → rgb_transition_audit.audit_rgb
→ edge_change_guard.inspect_edge_changes → board_transition_auditor.audit_transition
→ edge_confidence.analyze_board.

Extends the longest pure in-memory advisory chain with pure edge-confidence
analysis on a synthetic colour-label board after board-transition audit.
Confirms structural results only (grid_size/boundary/interior counts present;
no claim of live verification; inputs unchanged), no mutation of the GameState
or data, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
from occupancy_mask import build_occupancy_mask
from vision_validator import audit_data
from rgb_transition_audit import audit_rgb
from edge_change_guard import inspect_edge_changes
from board_transition_auditor import audit_transition
from edge_confidence import analyze_board
import main


class TestLongestAdvisoryChainObservationRegionColourMappingTimelineGeometrySimulatorFiringSequentialRecordOrderAmmoEvidenceAccessibilityOccupancyVisionRgbEdgeBoardTransitionEdgeConfidence(
    unittest.TestCase
):
    def test_rgb_then_edge_then_board_transition_extension(self):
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

        previous = copy.deepcopy(synthetic_data)
        current = copy.deepcopy(synthetic_data)
        original_previous = copy.deepcopy(previous)
        original_current = copy.deepcopy(current)

        rgb_result = audit_rgb(previous, current)
        self.assertIsInstance(rgb_result, dict)
        self.assertEqual(rgb_result.get("status"), "NO_SIGNIFICANT_RGB_CHANGE")
        self.assertFalse(rgb_result.get("visual_transition_verified", True))
        self.assertFalse(rgb_result.get("tile_removals_verified", True))

        # Edge-change inspection on colour boards (identical → UNCHANGED)
        prev_board = copy.deepcopy(board)
        curr_board = copy.deepcopy(board)
        original_prev_board = copy.deepcopy(prev_board)
        original_curr_board = copy.deepcopy(curr_board)

        edge_result = inspect_edge_changes(prev_board, curr_board)
        self.assertIsInstance(edge_result, dict)
        self.assertEqual(edge_result.get("status"), "UNCHANGED")
        self.assertEqual(edge_result.get("changed_cells"), 0)
        self.assertFalse(edge_result.get("board_transition_verified", True))
        self.assertFalse(edge_result.get("game_taps_enabled", True))

        # New extension: pure board-transition audit (identical boards → valid, zero changes)
        transition_result = audit_transition(prev_board, curr_board)
        self.assertIsInstance(transition_result, dict)
        self.assertTrue(transition_result.get("valid"))
        self.assertEqual(transition_result.get("errors"), [])
        self.assertEqual(transition_result.get("removed"), 0)
        self.assertEqual(transition_result.get("added"), 0)
        self.assertEqual(transition_result.get("recoloured"), 0)
        self.assertGreater(transition_result.get("unchanged", 0), 0)
        # No live-verification claims
        self.assertFalse(transition_result.get("board_transition_verified", True))
        self.assertFalse(transition_result.get("game_taps_enabled", True))
        self.assertFalse(transition_result.get("gameplay_verified", True))

        # New extension: pure edge-confidence analysis on the synthetic board
        conf_result = analyze_board(board)
        self.assertIsInstance(conf_result, dict)
        self.assertEqual(conf_result["grid_size"], [2, 2])
        self.assertEqual(conf_result["total_cells"], 4)
        self.assertEqual(conf_result["boundary_cells"], 4)
        self.assertEqual(conf_result["interior_cells"], 0)
        self.assertTrue(conf_result["all_cells_preserved"])
        self.assertFalse(conf_result["tile_removals_verified"])
        self.assertFalse(conf_result["board_transition_verified"])
        self.assertFalse(conf_result["game_taps_enabled"])
        self.assertFalse(conf_result["gameplay_verified"])
        self.assertFalse(conf_result["live_execution_allowed"])

        self.assertEqual(state.board, original_board)
        self.assertEqual(list(state.shooters.keys()), list(original_shooters.keys()))
        self.assertEqual(synthetic_data, original_data)
        self.assertEqual(previous, original_previous)
        self.assertEqual(current, original_current)
        self.assertEqual(prev_board, original_prev_board)
        self.assertEqual(curr_board, original_curr_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_edge_change_fail_closed(self):
        good = [["red"]]
        original = copy.deepcopy(good)

        with self.assertRaises(TypeError):
            inspect_edge_changes(None, good)
        with self.assertRaises(TypeError):
            inspect_edge_changes(good, "not-a-list")
        with self.assertRaises(ValueError):
            inspect_edge_changes(good, [["red"], ["cyan"]])  # row count differs

        self.assertEqual(good, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_board_transition_fail_closed(self):
        good = [["red"]]
        original = copy.deepcopy(good)

        with self.assertRaises(TypeError):
            audit_transition(None, good)
        with self.assertRaises(TypeError):
            audit_transition(good, "not-a-list")
        with self.assertRaises(ValueError):
            audit_transition(good, [["red"], ["cyan"]])  # row count differs
        with self.assertRaises(TypeError):
            audit_transition(good, [[123]])  # non-string cell

        self.assertEqual(good, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_edge_confidence_fail_closed(self):
        good = [["red"]]
        original = copy.deepcopy(good)

        with self.assertRaises(TypeError):
            analyze_board(None)
        with self.assertRaises(TypeError):
            analyze_board("not-a-list")
        with self.assertRaises(ValueError):
            analyze_board([])
        with self.assertRaises(TypeError):
            analyze_board([[123]])

        self.assertEqual(good, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
