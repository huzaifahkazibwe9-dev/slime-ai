#!/usr/bin/env python3
"""Originally named: test_vision_classify_topology_components_region_graph_detector_lane_edge_guard_transition_colour_mapping_reachability_readiness_occupancy_ammo_planning_conveyor_decision_powerup_advisory_chain.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain regression:
vision.classify_rgb → color_topology.analyze_board → color_components.find_components
→ region_graph.build_region_graph → region_detector.find_connected_regions
→ region_lane_mapper.map_lane_regions → edge_confidence.analyze_board
→ edge_change_guard.inspect_edge_changes → board_transition_auditor.audit_transition
→ colour_mapping_auditor.audit → reachability_auditor.trace_lane
→ readiness_coordinator.assess → occupancy_mask → ammo_reconciliation → planning_gate.evaluate_planning
→ conveyor_consistency_auditor.build_consistency_report → decision_planner.plan_next_decision
→ powerup_planner.evaluate_powerup_candidates.

Pure in-memory RGB classification assembled into a board, topology analyzed
(advisory only), connected components found (structural only), region graph built
(regions, adjacency, checks remain advisory), connected regions detected
(structural only), lane regions mapped from synthetic reachability (advisory only),
edge confidence analyzed (structural, all verification flags remain false),
edge changes inspected on a second synthetic board (advisory only, board_transition_verified=False),
board transition audited (structural counts only, valid=False on recolour, no gameplay flags),
colour mapping audited on synthetic board/shooter/mapping data (advisory only, verified=False),
reachability lane traced on the same board (structural only, no gameplay flags),
readiness assessed on a synthetic GameState (diagnostic only),
then provisional occupancy mask built, then synthetic ammo observation validated
(incomplete provenance keeps verified=False) and simulated ammo conservation checked,
then planning gate evaluated on incomplete synthetic report (all verified flags remain false),
then conveyor consistency audited on synthetic incomplete timeline/observations
(identity_verified=False, overall_status=INCONSISTENCIES_FOUND, gameplay_taps_enabled=False),
then decision_planner.plan_next_decision on incomplete synthetic report/state
(ordinary_move=None, all verification flags remain false),
then powerup_planner.evaluate_powerup_candidates on synthetic incomplete inventory
(game_action_performed=False, no purchase or selection performed, all verification flags remain false).
Confirms no mutation of source boards, state, timeline, observations, report or inventory, structural/diagnostic results only,
fail-closed on malformed inputs, and no gameplay verification or taps claimed.
GAME_TAPS_ENABLED remains False. No private fixtures or fabricated evidence.
Offline/advisory only.
"""

import copy
import unittest

from vision import classify_rgb
from color_topology import analyze_board
from color_components import find_components
from region_graph import build_region_graph
from region_detector import find_connected_regions
from region_lane_mapper import map_lane_regions
from edge_confidence import analyze_board as analyze_edge_confidence
from edge_change_guard import inspect_edge_changes
from board_transition_auditor import audit_transition
from colour_mapping_auditor import audit as audit_colour_mapping
from reachability_auditor import trace_lane
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from ammo_reconciliation import validate_ammo_observation, reconcile_simulated_ammo
from planning_gate import evaluate_planning
from conveyor_consistency_auditor import build_consistency_report
from decision_planner import plan_next_decision
from powerup_planner import evaluate_powerup_candidates
from powerups import PowerUpInventory
from game_state import GameState, Shooter
import main


def _make_synthetic_35_state():
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * 35 for _ in range(35)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    shooter = Shooter(
        id="synth-chain-1",
        color="red",
        ammo=3,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class VisionClassifyTopologyComponentsRegionGraphDetectorLaneEdgeGuardTransitionColourMappingReachabilityReadinessOccupancyAmmoPlanningConveyorDecisionPowerupAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_produces_advisory_results(self):
        samples = [
            (255, 0, 0),
            (255, 0, 0),
            (0, 255, 0),
            (0, 0, 255),
        ]
        labels = [classify_rgb(rgb) for rgb in samples]
        self.assertEqual(labels, ["red", "red", "green", "blue"])

        board = [
            [labels[0], labels[1]],
            [labels[2], labels[3]],
        ]
        original_board = copy.deepcopy(board)

        topology = analyze_board(board)
        self.assertIsInstance(topology, dict)
        self.assertFalse(topology.get("gameplay_verified", False))
        self.assertFalse(topology.get("pixel_removal_verified", False))
        self.assertFalse(topology.get("game_taps_enabled", False))
        self.assertIn("components", topology)
        self.assertGreaterEqual(len(topology["components"]), 1)
        self.assertEqual(board, original_board)

        components = find_components(board)
        self.assertIsInstance(components, dict)
        self.assertIn("red", components)
        self.assertEqual(components["red"][0]["size"], 2)
        self.assertEqual(board, original_board)

        graph = build_region_graph(board)
        self.assertIsInstance(graph, dict)
        self.assertEqual(graph["total_cells"], 4)
        self.assertEqual(graph["region_count"], 3)
        self.assertTrue(graph["checks"]["all_occupied_cells_assigned"])
        self.assertFalse(graph.get("gameplay_verified", False))
        self.assertFalse(graph.get("game_taps_enabled", False))
        self.assertEqual(board, original_board)

        regions = find_connected_regions(board, background="cyan")
        self.assertIsInstance(regions, list)
        self.assertGreaterEqual(len(regions), 1)
        self.assertEqual(board, original_board)

        reachability = {
            "lanes": [
                {"cells": [{"row": 0, "column": 0, "colour": "red"}]},
            ],
            "checks": {},
        }
        lane_map = map_lane_regions(board, graph, reachability)
        self.assertIsInstance(lane_map, dict)
        self.assertFalse(lane_map.get("gameplay_verified", False))
        self.assertFalse(lane_map.get("game_taps_enabled", False))
        self.assertEqual(board, original_board)

        edge_report = analyze_edge_confidence(board)
        self.assertIsInstance(edge_report, dict)
        self.assertFalse(edge_report.get("gameplay_verified", False))
        self.assertFalse(edge_report.get("tile_removals_verified", False))
        self.assertFalse(edge_report.get("board_transition_verified", False))
        self.assertFalse(edge_report.get("game_taps_enabled", False))
        self.assertEqual(board, original_board)

        modified = copy.deepcopy(board)
        modified[0][0] = "yellow"
        original_modified = copy.deepcopy(modified)
        change_report = inspect_edge_changes(board, modified)
        self.assertIsInstance(change_report, dict)
        self.assertEqual(change_report["changed_cells"], 1)
        self.assertEqual(change_report["edge_changes"], 1)
        self.assertEqual(change_report["interior_changes"], 0)
        self.assertFalse(change_report["board_transition_verified"])
        self.assertFalse(change_report["game_taps_enabled"])
        self.assertEqual(board, original_board)
        self.assertEqual(modified, original_modified)

        transition = audit_transition(board, modified)
        self.assertIsInstance(transition, dict)
        self.assertFalse(transition["valid"])
        self.assertIn("Existing tiles changed colour", transition["errors"])
        self.assertEqual(transition["recoloured"], 1)
        self.assertEqual(transition["removed"], 0)
        self.assertEqual(transition["added"], 0)
        self.assertEqual(board, original_board)
        self.assertEqual(modified, original_modified)

        board_data = {
            "board": board,
            "raw_rgb": [
                [[255, 0, 0], [255, 0, 0]],
                [[0, 255, 0], [0, 0, 255]],
            ],
            "grid_size": [2, 2],
        }
        shooter_data = {
            "visible_shooters": [
                {
                    "id": "synth-shooter-1",
                    "color": {"name": "red", "rgb": [255, 0, 0]},
                }
            ]
        }
        mapping_data = {"mappings": {}}
        original_board_data = copy.deepcopy(board_data)
        colour_report = audit_colour_mapping(board_data, shooter_data, mapping_data)
        self.assertIsInstance(colour_report, dict)
        self.assertFalse(colour_report.get("gameplay_verified", True))
        self.assertFalse(colour_report.get("gameplay_taps_enabled", True))
        self.assertIn("results", colour_report)
        self.assertGreaterEqual(len(colour_report["results"]), 1)
        self.assertFalse(colour_report["results"][0].get("verified", True))
        self.assertEqual(board_data, original_board_data)
        self.assertEqual(board, original_board)

        lane = trace_lane(board, (0, 0), "right", "red")
        self.assertIsInstance(lane, dict)
        self.assertIn(lane["status"], (
            "EXPOSED_MATCHING_RUN",
            "NO_MATCHING_TILES",
            "BLOCKED_BY_DIFFERENT_COLOUR",
            "MATCHING_RUN_THEN_BLOCKED",
        ))
        self.assertEqual(lane["target_colour"], "red")
        self.assertEqual(lane["first_cell"], (0, 0))
        self.assertEqual(lane["exposed_matching_count"], 2)
        self.assertFalse(lane.get("gameplay_verified", False))
        self.assertFalse(lane.get("game_taps_enabled", False))
        self.assertEqual(board, original_board)

        state = _make_synthetic_35_state()
        original_state_board = copy.deepcopy(state.board)
        readiness = assess(state, {}, {}, {}, {})
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))
        self.assertEqual(state.board, original_state_board)
        self.assertFalse(state.colour_mappings_verified)

        occupancy = build_occupancy_mask(board)
        self.assertEqual(occupancy["verified"], False)
        self.assertEqual(occupancy["foreground_total"], 3)
        self.assertIn("red", occupancy["foreground_counts"])
        self.assertEqual(board, original_board)

        # Synthetic ammo observation (advisory only; incomplete provenance keeps verified=False).
        incomplete_obs = {
            "position_id": "synth-pos-1",
            "capture_session_id": "synth-capture",
            "board_snapshot_id": "synth-snapshot",
            "observed_at": "2026-12-24T00:00:00Z",
            # missing ammo_verified_by_user=True
        }
        ammo_report = validate_ammo_observation("synth-pos-1", 5, incomplete_obs)
        self.assertIsInstance(ammo_report, dict)
        self.assertFalse(ammo_report["verified"])
        self.assertEqual(ammo_report["ammo"], 5)
        self.assertFalse(ammo_report["checks"]["explicit_user_confirmation"])

        # Conservation check on synthetic numbers (consistent path).
        recon = reconcile_simulated_ammo(10, 3, 7)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")
        self.assertEqual(recon["expected_remaining"], 7)

        # Inconsistent path remains non-verified for gameplay.
        recon_bad = reconcile_simulated_ammo(10, 3, 6)
        self.assertFalse(recon_bad["consistent"])
        self.assertEqual(recon_bad["status"], "AMMUNITION_DELTA_MISMATCH")

        # Synthetic planning gate on incomplete evidence (all verified flags remain false).
        synthetic_report = {
            "level": 1,
            "board_dimensions": [2, 2],
            "same_board_state_confirmed": False,
            "capture_freshness": {"fresh": False},
            "board_snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "synthetic-offline-not-a-game-capture",
            "captured_at": "2026-12-24T00:00:00+00:00",
            "timestamp_identified": True,
            "conveyor_identity_verified": False,
            "gameplay_verified": False,
            "confidence_audit": {
                "snapshot_match_verified": False,
                "source_snapshot_id": "sha256:" + "a" * 64,
            },
            "results": [{
                "position_id": "synth-pos-1",
                "observed_ammo": 5,
                "identity_verified": False,
                "planning_eligible": False,
                "ammo_evidence": {
                    "verified": False,
                    "position_id": "synth-pos-1",
                    "ammo": 5,
                    "capture_session_id": "synthetic-offline-not-a-game-capture",
                    "board_snapshot_id": "sha256:" + "a" * 64,
                    "observed_at": "2026-12-24T00:00:00+00:00",
                    "checks": {},
                },
                "scenarios": [{
                    "target_colour": "red",
                    "status": "EXPOSED_MATCHING_RUN",
                    "exposed_matching_count": 2,
                    "confidence_eligible": False,
                }],
            }],
        }
        original_report = copy.deepcopy(synthetic_report)
        planning = evaluate_planning(synthetic_report)
        self.assertIsInstance(planning, dict)
        self.assertFalse(planning.get("gameplay_verified", True))
        self.assertFalse(planning.get("game_taps_enabled", True))
        self.assertFalse(planning.get("actions_performed", True))
        self.assertFalse(planning.get("planning_evidence_verified", True))
        self.assertEqual(planning["decision"], "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertEqual(planning["counts"]["eligible_scenarios"], 0)
        self.assertEqual(synthetic_report, original_report)

        # Extend with conveyor consistency on synthetic incomplete timeline/observations
        timeline = {
            "sequence": ["bottom", "right"],  # incomplete vs expected 4-stage order
            "snapshots": [
                {"side": "bottom", "white_candidate": {"ammo": 5}},
                {"side": "right", "white_candidate": {"ammo": 4}},
            ],
            "sequence_confirmed_by_user": False,
            "timestamps_known": False,
        }
        original_obs = {
            "bottom_1": {"position_id": "bottom_1", "ammo": 10, "colour": "white"},
        }
        original_timeline = copy.deepcopy(timeline)
        original_obs_copy = copy.deepcopy(original_obs)
        consistency = build_consistency_report(timeline, original_obs)
        self.assertIsInstance(consistency, dict)
        self.assertEqual(consistency.get("report_type"), "conveyor_consistency_audit")
        self.assertFalse(consistency.get("identity_verified", True))
        self.assertFalse(consistency.get("gameplay_taps_enabled", True))
        self.assertEqual(consistency.get("overall_status"), "INCONSISTENCIES_FOUND")
        self.assertFalse(consistency.get("gameplay_verified", False))
        self.assertEqual(timeline, original_timeline)
        self.assertEqual(original_obs, original_obs_copy)

        # Extend with decision planner on incomplete synthetic report and state (ordinary_move remains None).
        decision_state = _make_synthetic_35_state()
        original_decision_state_board = copy.deepcopy(decision_state.board)
        decision = plan_next_decision(
            decision_state,
            planning_report=synthetic_report,
            identity_audit={"verified": False},
            candidate_report={"eligible": False},
            snapshot_report={"fresh": False},
        )
        self.assertIsInstance(decision, dict)
        self.assertIsNone(decision.get("ordinary_move"))
        self.assertTrue(decision.get("ordinary_move_evidence_gated"))
        self.assertFalse(decision.get("gameplay_verified", True))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertFalse(decision.get("actions_performed", True))
        self.assertIsNone(decision.get("powerup_advice"))
        self.assertEqual(decision_state.board, original_decision_state_board)
        self.assertEqual(synthetic_report, original_report)

        # Extend with powerup planner on synthetic incomplete inventory (no purchase or selection performed).
        powerup_state = _make_synthetic_35_state()
        original_powerup_state_board = copy.deepcopy(powerup_state.board)
        inventory = PowerUpInventory()  # all unknown (None)
        original_inventory = copy.deepcopy(inventory)
        powerup_result = evaluate_powerup_candidates(powerup_state, inventory)
        self.assertIsInstance(powerup_result, dict)
        self.assertFalse(powerup_result.get("game_action_performed", True))
        self.assertTrue(powerup_result.get("inventory_unchanged", False))
        self.assertTrue(powerup_result.get("state_unchanged", False))
        # Candidates may be produced for colour-targeted effects but remain advisory only.
        for candidate in powerup_result.get("candidates", []):
            self.assertFalse(candidate.get("game_action_performed", True))
        self.assertEqual(powerup_state.board, original_powerup_state_board)
        self.assertEqual(inventory, original_inventory)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            analyze_board(None)
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red"], "not-a-list"])
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph(None)
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions(None)
        with self.assertRaises((TypeError, ValueError)):
            map_lane_regions(None, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            analyze_edge_confidence(None)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(None, [["a"]])
        with self.assertRaises((TypeError, ValueError)):
            audit_colour_mapping(None, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(None, (0, 0), "right", "red")
        with self.assertRaises((TypeError, ValueError)):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb([1, 2])
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation(None, 5, {})
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation("pos", 5, None)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_planning(None)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_planning("not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report(None, {})
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report({}, "not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report({"snapshots": "bad"}, {})
        with self.assertRaises((TypeError, ValueError)):
            plan_next_decision(None)
        with self.assertRaises((TypeError, ValueError)):
            plan_next_decision("not-a-state")
        with self.assertRaises((TypeError, ValueError)):
            plan_next_decision(_make_synthetic_35_state(), planning_report="not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_powerup_candidates(None, PowerUpInventory())
        with self.assertRaises((TypeError, ValueError)):
            evaluate_powerup_candidates(_make_synthetic_35_state(), "not-an-inventory")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_powerup_candidates(_make_synthetic_35_state(), PowerUpInventory(), hidden_board_circles="not-a-list")
        # reconcile_simulated_ammo is pure and returns a dict for bad counts; no raise expected for non-int.

    def test_main_taps_still_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
