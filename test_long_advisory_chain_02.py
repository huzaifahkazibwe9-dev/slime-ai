#!/usr/bin/env python3
"""Originally named: test_vision_classify_topology_components_region_graph_detector_lane_edge_guard_transition_colour_mapping_reachability_readiness_occupancy_ammo_planning_conveyor_decision_shooter_order_sequential_firing_path_firing_sim_resource_advisory_chain.py
Shortened to avoid CI compileall filename length limits (NAME_MAX/pycache).
"""
"""Synthetic offline advisory-chain extension:
... → sequential_firing_simulator.simulate_sequence → firing_evaluator.trace_firing_path → firing_simulator.simulate → resource_manager.ResourceManager.

Extends the longest pure in-memory advisory chain (vision → ... → sequential_firing → firing_path → firing_sim)
with ResourceManager operating-mode guards on synthetic data.
Confirms IDLE start, PLAY blocked while taps disabled, can_process("PLAY") is False,
no mutation of prior inputs, fail-closed on malformed mode/task, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from shooter_order_planner import prepare_groups
from sequential_firing_simulator import simulate_sequence
from firing_evaluator import trace_firing_path
from firing_simulator import simulate as simulate_firing
from resource_manager import ResourceManager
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


class VisionClassifyTopologyComponentsRegionGraphDetectorLaneEdgeGuardTransitionColourMappingReachabilityReadinessOccupancyAmmoPlanningConveyorDecisionShooterOrderSequentialFiringPathFiringSimResourceAdvisoryChainTests(unittest.TestCase):
    def test_synthetic_chain_extension_with_resource_manager(self):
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

        # Prior firing path
        path = trace_firing_path(state, entry_cell=(0, 0), direction="right")
        self.assertIsInstance(path, dict)
        self.assertTrue(path.get("found", False))
        self.assertEqual(path.get("colour"), "red")
        self.assertFalse(path.get("gameplay_verified", True))
        self.assertFalse(path.get("game_taps_enabled", True))
        self.assertFalse(path.get("live_execution_allowed", True))
        self.assertFalse(path.get("gameplay_actions_performed", True))
        self.assertEqual(state.board, original_state.board)

        # Extension: firing_simulator.simulate on the synthetic 35x35 board
        # Lane 0 top_down starts at (0,0) red, removes two reds then hits cyan.
        original_board_35 = copy.deepcopy(state.board)
        sim = simulate_firing(state.board, direction="top_down", lane=0, colour="red", ammo=5)
        self.assertIsInstance(sim, dict)
        self.assertEqual(sim.get("removed_count"), 2)
        self.assertEqual(sim.get("shots_used"), 2)
        self.assertEqual(sim.get("status"), "BLOCKED_BY_DIFFERENT_COLOUR")
        self.assertEqual(sim.get("shooter_colour"), "red")
        # Caller board is never mutated (internal deep copy).
        self.assertEqual(state.board, original_board_35)
        self.assertEqual(state.board, original_state.board)

        # Extension: ResourceManager mode guards (taps remain disabled)
        manager = ResourceManager()
        status = manager.status()
        self.assertEqual(status["mode"], "IDLE")
        self.assertFalse(status["game_taps_enabled"])
        self.assertFalse(manager.can_process("PLAY"))
        self.assertFalse(manager.can_process("ANALYSE"))  # not in ANALYSE mode
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        # After failed PLAY attempt, still IDLE and taps false
        self.assertEqual(manager.mode.value, "IDLE")
        self.assertFalse(manager.game_taps_enabled)
        # Can enter ANALYSE (advisory only)
        manager.set_mode("ANALYSE")
        self.assertTrue(manager.can_process("ANALYSE"))
        self.assertFalse(manager.can_process("PLAY"))
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertEqual(state.board, original_state.board)

    def test_resource_manager_fail_closed_on_malformed(self):
        manager = ResourceManager()
        with self.assertRaises(TypeError):
            manager.set_mode(123)
        with self.assertRaises(ValueError):
            manager.set_mode("INVALID_MODE")
        with self.assertRaises(TypeError):
            manager.can_process(None)
        self.assertFalse(manager.game_taps_enabled)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_firing_sim_fail_closed_on_malformed(self):
        state = _make_synthetic_35_state()
        with self.assertRaises(TypeError):
            simulate_firing(None, "top_down", 0, "red", 1)
        with self.assertRaises(ValueError):
            simulate_firing(state.board, "invalid_dir", 0, "red", 1)
        with self.assertRaises(ValueError):
            simulate_firing(state.board, "top_down", -1, "red", 1)
        with self.assertRaises(TypeError):
            simulate_firing(state.board, "top_down", 0, "red", "not_int")
        with self.assertRaises(TypeError):
            simulate_firing(state.board, "top_down", 0, 123, 1)  # bad colour type
        with self.assertRaises(ValueError):
            simulate_firing(state.board, "top_down", 0, "   ", 1)  # whitespace colour
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
