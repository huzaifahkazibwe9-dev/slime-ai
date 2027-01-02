#!/usr/bin/env python3
"""Originally named: test_vision_classify_topology_components_region_graph_detector_lane_edge_guard_transition_colour_mapping_reachability_readiness_occupancy_ammo_planning_conveyor_decision_shooter_order_sequential_firing_path_advisory_chain.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → sequential_firing_simulator.simulate_sequence → firing_evaluator.trace_firing_path.

Extends the longest pure in-memory advisory chain (vision → ... → sequential_firing)
with firing_evaluator.trace_firing_path on the same synthetic GameState.
Confirms structural path results only, gameplay flags remain false, no mutation of inputs,
fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from shooter_order_planner import prepare_groups
from sequential_firing_simulator import simulate_sequence
from firing_evaluator import trace_firing_path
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


class VisionClassifyTopologyComponentsRegionGraphDetectorLaneEdgeGuardTransitionColourMappingReachabilityReadinessOccupancyAmmoPlanningConveyorDecisionShooterOrderSequentialFiringPathAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_firing_path(self):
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

        # Prior sequential simulation
        board = _tiny_board()
        original_board = copy.deepcopy(board)
        sim_shooters = [
            {"id": "h1", "direction": "top_down", "lane": 0, "colour": "red", "ammo": 2},
        ]
        sim_result = simulate_sequence(board, sim_shooters)
        self.assertIsInstance(sim_result, dict)
        self.assertFalse(sim_result.get("gameplay_actions_performed", True))
        self.assertTrue(sim_result.get("original_board_unchanged", False))
        self.assertEqual(board, original_board)

        # Extension: trace_firing_path on synthetic state
        path = trace_firing_path(state, entry_cell=(0, 0), direction="right")
        self.assertIsInstance(path, dict)
        self.assertTrue(path.get("found", False))
        self.assertEqual(path.get("colour"), "red")
        self.assertFalse(path.get("gameplay_verified", True))
        self.assertFalse(path.get("game_taps_enabled", True))
        self.assertFalse(path.get("live_execution_allowed", True))
        self.assertFalse(path.get("gameplay_actions_performed", True))
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_trace_firing_path_fail_closed_on_malformed(self):
        state = _make_synthetic_35_state()
        with self.assertRaises(TypeError):
            trace_firing_path(None, (0, 0), "right")
        with self.assertRaises(ValueError):
            trace_firing_path(state, (0, 0), "invalid_dir")
        with self.assertRaises(TypeError):
            trace_firing_path(state, "not_a_cell", "right")
        with self.assertRaises(TypeError):
            trace_firing_path(state, (True, 0), "right")
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
