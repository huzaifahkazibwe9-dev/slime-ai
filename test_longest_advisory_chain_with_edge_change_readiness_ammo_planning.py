#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → color_topology.analyze_board → color_components.find_components
→ reachability_confidence.observation_confidence
→ edge_change_guard.inspect_edge_changes
→ readiness_coordinator.assess
→ ammo_reconciliation.validate_ammo_observation / reconcile_simulated_ammo → planning_gate.evaluate_planning.

Extends the longest pure in-memory advisory chain with ammunition observation
validation and simulated-ammo conservation check on synthetic incomplete records
after readiness assessment, then planning-gate evaluation on a synthetic incomplete
reachability report. Confirms structural results only (verified=False without
explicit human confirmation; consistent only when math matches; planning_evidence_verified
and gameplay flags remain False), source data unchanged, no mutation of boards/state/
observations/reports, fail-closed on malformed inputs (TypeError), and GAME_TAPS_ENABLED
remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from region_detector import find_connected_regions
from region_graph import build_region_graph
from edge_confidence import analyze_board as analyze_edge
from region_lane_mapper import map_lane_regions
from occupancy_mask import build_occupancy_mask
from color_topology import analyze_board as analyze_topology
from color_components import find_components
from reachability_confidence import observation_confidence
from edge_change_guard import inspect_edge_changes
from readiness_coordinator import assess as assess_readiness
from ammo_reconciliation import validate_ammo_observation, reconcile_simulated_ammo
from planning_gate import evaluate_planning
from game_state import GameState
import main


class LongestAdvisoryChainWithEdgeChangeReadinessAmmoTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_edge_change_readiness_and_ammo(self):
        board = [
            ["red", "red", "cyan", "cyan"],
            ["cyan", "red", "cyan", "blue"],
            ["cyan", "cyan", "blue", "blue"],
        ]
        original_board = copy.deepcopy(board)

        # Prior steps in the chain (structural only)
        prior_regions = find_connected_regions(board)
        self.assertIsInstance(prior_regions, list)

        graph = build_region_graph(board)
        self.assertIsInstance(graph, dict)
        self.assertGreaterEqual(graph.get("region_count", 0), 1)
        self.assertFalse(graph.get("gameplay_verified", True))
        self.assertFalse(graph.get("game_taps_enabled", True))

        edge_report = analyze_edge(board)
        self.assertIsInstance(edge_report, dict)
        self.assertEqual(edge_report["grid_size"], [3, 4])
        self.assertFalse(edge_report.get("tile_removals_verified", True))
        self.assertFalse(edge_report.get("board_transition_verified", True))
        self.assertFalse(edge_report.get("game_taps_enabled", True))

        # Minimal synthetic reachability for the prior mapper step
        synthetic_reachability = {
            "results": [
                {
                    "position_id": "synthetic-pos-0",
                    "direction": "right",
                    "first_cell": [0, 0],
                    "observed_colour": "red",
                    "observed_ammo": 1,
                    "identity_verified": False,
                    "scenarios": [
                        {
                            "target_colour": "red",
                            "status": "EXPOSED_MATCHING_RUN",
                            "exposed_matching_cells": [
                                {"row": 0, "column": 0, "colour": "red"},
                                {"row": 0, "column": 1, "colour": "red"},
                            ],
                            "matching_tiles_behind_blocker": [],
                            "lane_cells": [
                                {"row": 0, "column": 0, "colour": "red"},
                                {"row": 0, "column": 1, "colour": "red"},
                            ],
                            "first_blocker": None,
                        }
                    ],
                }
            ]
        }
        original_reach = copy.deepcopy(synthetic_reachability)

        confidence = [
            ["requires_confirmation", "requires_confirmation", "requires_confirmation", "requires_confirmation"],
            ["requires_confirmation", "provisional", "provisional", "requires_confirmation"],
            ["requires_confirmation", "requires_confirmation", "requires_confirmation", "requires_confirmation"],
        ]

        lane_report = map_lane_regions(board, graph, synthetic_reachability, confidence)
        self.assertIsInstance(lane_report, dict)
        self.assertEqual(lane_report["grid_size"], [3, 4])
        self.assertFalse(lane_report.get("gameplay_verified", True))
        self.assertFalse(lane_report.get("game_taps_enabled", True))

        mask_report = build_occupancy_mask(board)
        self.assertIsInstance(mask_report, dict)
        self.assertEqual(mask_report["width"], 4)
        self.assertEqual(mask_report["height"], 3)
        self.assertFalse(mask_report.get("verified", True))

        topology = analyze_topology(board)
        self.assertIsInstance(topology, dict)
        self.assertEqual(topology["grid_size"], [3, 4])
        self.assertEqual(topology["total_cells"], 12)
        self.assertFalse(topology.get("gameplay_verified", True))
        self.assertFalse(topology.get("game_taps_enabled", True))

        components = find_components(board)
        self.assertIsInstance(components, dict)
        self.assertIn("red", components)

        # provisional board confidence matrix
        conf_matrix = observation_confidence(board)
        self.assertIsInstance(conf_matrix, list)
        self.assertEqual(len(conf_matrix), 3)
        self.assertEqual(len(conf_matrix[0]), 4)
        self.assertEqual(conf_matrix[0][0], "requires_confirmation")
        self.assertEqual(conf_matrix[1][1], "provisional")
        self.assertEqual(conf_matrix[1][2], "provisional")
        for row in conf_matrix:
            for cell in row:
                self.assertIn(cell, ("requires_confirmation", "provisional"))
                self.assertNotEqual(cell, "confirmed")

        # edge-change inspection on a one-edge-cell modification
        modified_board = copy.deepcopy(board)
        modified_board[0][0] = "green"  # edge cell
        original_modified = copy.deepcopy(modified_board)

        change_report = inspect_edge_changes(board, modified_board)
        self.assertIsInstance(change_report, dict)
        self.assertEqual(change_report["status"], "EDGE_CHANGE_REQUIRES_VALIDATION")
        self.assertEqual(change_report["changed_cells"], 1)
        self.assertEqual(change_report["edge_changes"], 1)
        self.assertEqual(change_report["interior_changes"], 0)
        self.assertFalse(change_report["board_transition_verified"])
        self.assertFalse(change_report["game_taps_enabled"])
        self.assertEqual(len(change_report["changes"]), 1)
        self.assertTrue(change_report["changes"][0]["edge"])

        # readiness assessment on incomplete synthetic GameState
        state = GameState(board=copy.deepcopy(board))
        state.colour_mappings_verified = False
        original_state_board = copy.deepcopy(state.board)

        readiness = assess_readiness(state, {}, {}, {}, {})
        self.assertIsInstance(readiness, dict)
        self.assertIn("checks", readiness)
        self.assertIsInstance(readiness["checks"], dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(readiness.get("diagnostic_ready", True))
        self.assertNotIn(True, [
            readiness.get(k) for k in readiness
            if isinstance(k, str) and "verified" in k.lower()
        ])

        # New step: ammo observation validation on synthetic incomplete record
        # (no human confirmation, deliberately incomplete provenance)
        ammo_observations = {
            "position_id": "bottom_1",
            "capture_session_id": "synthetic-offline-not-a-game-capture",
            "board_snapshot_id": "sha256:" + "b" * 64,
            "observed_at": "2026-12-26T12:00:00+00:00",
            "ammo_verified_by_user": False,
        }
        original_ammo_obs = copy.deepcopy(ammo_observations)

        ammo_evidence = validate_ammo_observation("bottom_1", 12, ammo_observations)
        self.assertIsInstance(ammo_evidence, dict)
        self.assertFalse(ammo_evidence.get("verified", True))
        self.assertFalse(ammo_evidence["checks"].get("explicit_user_confirmation", True))
        self.assertTrue(ammo_evidence["checks"].get("ammo_is_non_negative_integer", False))
        self.assertEqual(ammo_evidence.get("ammo"), 12)
        self.assertEqual(ammo_evidence.get("source"), "conveyor_visual_observation")

        # Simulated conservation check (math matches → consistent, still advisory)
        recon = reconcile_simulated_ammo(20, 7, 13)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")
        self.assertEqual(recon["expected_remaining"], 13)

        # Mismatch case remains non-consistent
        mismatch = reconcile_simulated_ammo(20, 7, 12)
        self.assertFalse(mismatch["consistent"])
        self.assertEqual(mismatch["status"], "AMMUNITION_DELTA_MISMATCH")

        # Invalid counts fail closed without exception but return invalid status
        invalid = reconcile_simulated_ammo(-1, 0, 0)
        self.assertFalse(invalid["consistent"])
        self.assertEqual(invalid["status"], "INVALID_AMMUNITION_COUNTS")

        # Source data unchanged; neither board, state, nor observations mutated
        self.assertEqual(board, original_board)
        self.assertEqual(modified_board, original_modified)
        self.assertEqual(synthetic_reachability, original_reach)
        self.assertEqual(state.board, original_state_board)
        self.assertEqual(ammo_observations, original_ammo_obs)

        # Fail-closed on malformed inputs for the new step
        with self.assertRaises(TypeError):
            validate_ammo_observation(None, 1, ammo_observations)
        with self.assertRaises(TypeError):
            validate_ammo_observation("", 1, ammo_observations)
        with self.assertRaises(TypeError):
            validate_ammo_observation("bottom_1", 1, None)
        with self.assertRaises(TypeError):
            validate_ammo_observation("bottom_1", 1, "not-a-dict")

        # Planning-gate evaluation on synthetic incomplete reachability report
        # (no verified evidence; all safety flags must remain False)
        synthetic_planning_report = {
            "results": [
                {
                    "position_id": "synthetic-pos-0",
                    "observed_ammo": 1,
                    "identity_verified": False,
                    "scenarios": [
                        {
                            "target_colour": "red",
                            "status": "EXPOSED_MATCHING_RUN",
                            "exposed_matching_cells": [{"row": 0, "column": 0, "colour": "red"}],
                        }
                    ],
                }
            ],
            "same_board_state_confirmed": False,
            "capture_freshness": {"fresh": False},
            "conveyor_identity_verified": False,
            "gameplay_verified": False,
            "board_snapshot_id": None,
            "capture_session_id": None,
            "confidence_audit": {"snapshot_match_verified": False},
        }
        original_planning = copy.deepcopy(synthetic_planning_report)

        gate_result = evaluate_planning(synthetic_planning_report)
        self.assertIsInstance(gate_result, dict)
        self.assertFalse(gate_result.get("planning_evidence_verified", True))
        self.assertFalse(gate_result.get("gameplay_verified", True))
        self.assertFalse(gate_result.get("game_taps_enabled", True))
        self.assertFalse(gate_result.get("actions_performed", True))
        self.assertEqual(gate_result.get("eligible_scenarios", 0), 0)
        # Input report unchanged
        self.assertEqual(synthetic_planning_report, original_planning)

        # Fail-closed on malformed planning input
        with self.assertRaises(TypeError):
            evaluate_planning(None)
        with self.assertRaises(TypeError):
            evaluate_planning("not-a-dict")

        # Prior fail-closed checks still hold
        with self.assertRaises(TypeError):
            assess_readiness(None, {}, {}, {}, {})
        with self.assertRaises(TypeError):
            inspect_edge_changes(None, board)
        with self.assertRaises(TypeError):
            observation_confidence(None)

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_minimal_valid_edge_change_readiness_ammo_then_planning(self):
        previous = [["red"]]
        current = [["blue"]]
        report = inspect_edge_changes(previous, current)
        self.assertEqual(report["status"], "EDGE_CHANGE_REQUIRES_VALIDATION")
        self.assertFalse(report["board_transition_verified"])

        state = GameState(board=previous)
        state.colour_mappings_verified = False
        readiness = assess_readiness(state, {}, {}, {}, {})
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])

        obs = {"ammo_verified_by_user": False}
        evidence = validate_ammo_observation("p1", 5, obs)
        self.assertFalse(evidence["verified"])

        recon = reconcile_simulated_ammo(10, 3, 7)
        self.assertTrue(recon["consistent"])

        planning_report = {"results": [], "gameplay_verified": False}
        gate = evaluate_planning(planning_report)
        self.assertFalse(gate.get("planning_evidence_verified", True))
        self.assertFalse(gate.get("game_taps_enabled", True))


if __name__ == "__main__":
    unittest.main()

