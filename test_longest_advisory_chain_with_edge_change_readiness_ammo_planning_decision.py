#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → color_topology.analyze_board → color_components.find_components
→ reachability_confidence.observation_confidence
→ edge_change_guard.inspect_edge_changes
→ readiness_coordinator.assess
→ ammo_reconciliation.validate_ammo_observation / reconcile_simulated_ammo
→ planning_gate.evaluate_planning → decision_planner.plan_next_decision.

Extends the longest pure in-memory advisory chain with decision planning
(ordinary-move + optional power-up advice) on a synthetic incomplete GameState
and planning report after the planning gate. Confirms structural results only
(ordinary_move_evidence_gated=True; gameplay_verified/game_taps_enabled/
actions_performed remain False), source data unchanged, no mutation of boards/
state/reports, fail-closed on malformed inputs (TypeError), and
GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from region_detector import find_connected_regions
from region_graph import build_region_graph
from edge_confidence import analyze_board as analyze_edge
from occupancy_mask import build_occupancy_mask
from color_topology import analyze_board as analyze_topology
from color_components import find_components
from reachability_confidence import observation_confidence
from edge_change_guard import inspect_edge_changes
from readiness_coordinator import assess as assess_readiness
from ammo_reconciliation import validate_ammo_observation, reconcile_simulated_ammo
from planning_gate import evaluate_planning
from decision_planner import plan_next_decision
from game_state import GameState
from powerups import PowerUpInventory
import main


class LongestAdvisoryChainWithEdgeChangeReadinessAmmoPlanningDecisionTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_decision(self):
        board = [
            ["red", "red", "cyan", "cyan"],
            ["cyan", "red", "cyan", "blue"],
            ["cyan", "cyan", "blue", "blue"],
        ]
        original_board = copy.deepcopy(board)

        # Prior steps (structural only; abbreviated for the extension)
        prior_regions = find_connected_regions(board)
        self.assertIsInstance(prior_regions, list)

        graph = build_region_graph(board)
        self.assertIsInstance(graph, dict)
        self.assertFalse(graph.get("game_taps_enabled", True))

        edge_report = analyze_edge(board)
        self.assertFalse(edge_report.get("game_taps_enabled", True))

        # Synthetic incomplete reachability / planning report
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

        # Prior gate step
        gate_result = evaluate_planning(synthetic_planning_report)
        self.assertFalse(gate_result.get("planning_evidence_verified", True))
        self.assertFalse(gate_result.get("game_taps_enabled", True))
        self.assertEqual(synthetic_planning_report, original_planning)

        # Synthetic incomplete GameState for decision
        state = GameState(board=board)
        state.colour_mappings_verified = False
        original_state_board = copy.deepcopy(state.board)

        # Decision step (no power-up inventory → powerup_advice is None)
        decision = plan_next_decision(
            state,
            planning_report=synthetic_planning_report,
        )
        self.assertIsInstance(decision, dict)
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("gameplay_verified", True))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertFalse(decision.get("actions_performed", True))
        self.assertIsNone(decision.get("powerup_advice"))
        # Inputs unchanged
        self.assertEqual(board, original_board)
        self.assertEqual(state.board, original_state_board)
        self.assertEqual(synthetic_planning_report, original_planning)

        # With empty power-up inventory (still advisory only)
        inventory = PowerUpInventory()
        decision_with_pu = plan_next_decision(
            state,
            planning_report=synthetic_planning_report,
            powerup_inventory=inventory,
        )
        self.assertFalse(decision_with_pu.get("gameplay_verified", True))
        self.assertFalse(decision_with_pu.get("game_taps_enabled", True))
        self.assertIsInstance(decision_with_pu.get("powerup_advice"), dict)
        self.assertFalse(decision_with_pu["powerup_advice"].get("game_action_performed", True))
        self.assertTrue(decision_with_pu["powerup_advice"].get("inventory_unchanged", False))

        # Fail-closed on malformed inputs for the new step
        with self.assertRaises(TypeError):
            plan_next_decision(None)
        with self.assertRaises(TypeError):
            plan_next_decision("not-a-state")
        with self.assertRaises(TypeError):
            plan_next_decision(state, planning_report="not-a-dict")
        with self.assertRaises(TypeError):
            plan_next_decision(state, powerup_inventory="not-inventory")

        # Prior fail-closed still hold
        with self.assertRaises(TypeError):
            evaluate_planning(None)
        with self.assertRaises(TypeError):
            assess_readiness(None, {}, {}, {}, {})

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_minimal_valid_decision_after_planning_gate(self):
        state = GameState(board=[["red"]])
        state.colour_mappings_verified = False
        planning_report = {"results": [], "gameplay_verified": False}
        decision = plan_next_decision(state, planning_report=planning_report)
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertFalse(decision.get("gameplay_verified", True))


if __name__ == "__main__":
    unittest.main()
