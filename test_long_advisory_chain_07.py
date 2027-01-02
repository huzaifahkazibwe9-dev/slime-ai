#!/usr/bin/env python3
"""Originally named: test_vision_classify_topology_components_region_graph_detector_lane_edge_guard_transition_colour_mapping_reachability_readiness_occupancy_ammo_planning_conveyor_decision_shooter_order_advisory_chain.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → decision_planner.plan_next_decision → shooter_order_planner.prepare_groups.

Extends the longest pure in-memory advisory chain (vision → ... → conveyor_consistency → decision_planner)
with shooter_order_planner.prepare_groups on synthetic incomplete shooters.
Confirms structural grouping only, no mutation of inputs, all verification flags remain false,
fail-closed on malformed shooters or capacity, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from shooter_order_planner import prepare_groups
from game_state import GameState, Shooter
import main


def _make_synthetic_35_state():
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


def _minimal_shooter(sid="s1", colour="cyan", ammo=1, direction="top_down", lane=0, group_id=None):
    s = {
        "id": sid,
        "direction": direction,
        "lane": lane,
        "colour": colour,
        "ammo": ammo,
    }
    if group_id is not None:
        s["group_id"] = group_id
    return s


class VisionClassifyTopologyComponentsRegionGraphDetectorLaneEdgeGuardTransitionColourMappingReachabilityReadinessOccupancyAmmoPlanningConveyorDecisionShooterOrderAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_shooter_order(self):
        state = _make_synthetic_35_state()
        original_state = copy.deepcopy(state)
        planning_report = {"verified": False, "candidates": []}

        decision = plan_next_decision(state, planning_report=planning_report)
        self.assertIsNone(decision.get("ordinary_move"))
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("gameplay_verified", False))
        self.assertFalse(decision.get("game_taps_enabled", False))

        # Extension: prepare groups from synthetic shooters (advisory only)
        shooters = [
            _minimal_shooter("s1", "red", 3, "top_down", 0),
            _minimal_shooter("s2", "green", 2, "top_down", 1, group_id="g1"),
        ]
        original_shooters = copy.deepcopy(shooters)
        groups = prepare_groups(shooters, conveyor_capacity=5)
        self.assertIsInstance(groups, dict)
        self.assertGreaterEqual(len(groups), 1)
        # No mutation
        self.assertEqual(shooters, original_shooters)
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_prepare_groups_fail_closed_on_malformed(self):
        with self.assertRaises(TypeError):
            prepare_groups(None)
        with self.assertRaises(ValueError):
            prepare_groups([])
        with self.assertRaises(ValueError):
            prepare_groups([_minimal_shooter()], conveyor_capacity=0)
        with self.assertRaises(TypeError):
            prepare_groups([_minimal_shooter()], conveyor_capacity=True)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
