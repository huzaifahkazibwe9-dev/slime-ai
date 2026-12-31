#!/usr/bin/env python3
"""Originally named: test_vision_classify_topology_components_region_graph_detector_lane_edge_guard_transition_colour_mapping_reachability_readiness_occupancy_ammo_planning_conveyor_decision_shooter_order_sequential_advisory_chain.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → shooter_order_planner.prepare_groups → sequential_firing_simulator.simulate_sequence.

Extends the longest pure in-memory advisory chain (vision → ... → decision_planner → shooter_order)
with sequential_firing_simulator.simulate_sequence on a synthetic small board and incomplete shooters.
Confirms original board unchanged, gameplay_actions_performed=False, structural results only,
no mutation of inputs, fail-closed on malformed board/shooters, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from shooter_order_planner import prepare_groups
from sequential_firing_simulator import simulate_sequence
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


def _tiny_board():
    return [
        ["red", "cyan", None],
        ["red", None, "cyan"],
    ]


class VisionClassifyTopologyComponentsRegionGraphDetectorLaneEdgeGuardTransitionColourMappingReachabilityReadinessOccupancyAmmoPlanningConveyorDecisionShooterOrderSequentialAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_sequential_firing(self):
        state = _make_synthetic_35_state()
        original_state = copy.deepcopy(state)
        planning_report = {"verified": False, "candidates": []}

        decision = plan_next_decision(state, planning_report=planning_report)
        self.assertIsNone(decision.get("ordinary_move"))
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("gameplay_verified", False))
        self.assertFalse(decision.get("game_taps_enabled", False))

        shooters = [
            _minimal_shooter("s1", "red", 3, "top_down", 0),
            _minimal_shooter("s2", "green", 2, "top_down", 1, group_id="g1"),
        ]
        original_shooters = copy.deepcopy(shooters)
        groups = prepare_groups(shooters, conveyor_capacity=5)
        self.assertIsInstance(groups, dict)
        self.assertGreaterEqual(len(groups), 1)
        self.assertEqual(shooters, original_shooters)

        # Extension: sequential simulation on tiny synthetic board
        board = _tiny_board()
        original_board = copy.deepcopy(board)
        sim_shooters = [
            {"id": "h1", "direction": "top_down", "lane": 0, "colour": "red", "ammo": 2},
        ]
        result = simulate_sequence(board, sim_shooters)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertTrue(result.get("original_board_unchanged", False))
        self.assertEqual(board, original_board)
        self.assertGreaterEqual(result.get("shooters_simulated", 0), 1)
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_simulate_sequence_fail_closed_on_malformed(self):
        with self.assertRaises(TypeError):
            simulate_sequence(None, [])
        with self.assertRaises(TypeError):
            simulate_sequence([["red"]], None)
        with self.assertRaises(ValueError):
            simulate_sequence([], [])
        with self.assertRaises(ValueError):
            simulate_sequence([["red"], ["cyan", "blue"]], [])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
