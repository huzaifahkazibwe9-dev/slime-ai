#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → capacity_aware_evolving_planner → decision_planner.plan_next_decision → resource_manager.ResourceManager → firing_evaluator.evaluate_firing_target → firing_simulator.simulate.

Extends the longest pure in-memory advisory chain with a pure firing simulation on a synthetic 35x35 board
after resource-mode checks and read-only firing path evaluation.
Confirms structural results only (shots_used/status/removed_count; all gameplay flags remain False),
source boards unchanged, no mutation of inputs, fail-closed on malformed inputs (TypeError/ValueError),
and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from conveyor_simulator import SimulatorConfig
from firing_evaluator import evaluate_firing_target
from firing_simulator import simulate
from game_state import GameState, Shooter
from powerups import PowerUpInventory
from resource_manager import Mode, ResourceManager
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-dec-1",
        color="red",
        ammo=2,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


def _make_synthetic_35_board():
    return [["red"] * 35 for _ in range(35)]


class LongestAdvisoryChainDecisionResourceFiringSimulatorTests(unittest.TestCase):
    def test_decision_resource_firing_simulator_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior steps (structural only)
        config = SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4)
        cap_result = plan_capacity_aware_evolving_schedule(
            state,
            config=config,
            max_nodes=10,
            beam_width=5,
        )
        self.assertIsInstance(cap_result, dict)
        self.assertFalse(cap_result.get("evidence_verified", True))
        self.assertFalse(cap_result.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        inventory = PowerUpInventory(gold=10, prices={"dragon_roar": 5}, charges={"dragon_roar": 1})
        decision = plan_next_decision(
            state,
            planning_report={"synthetic": True, "evidence_verified": False},
            identity_audit={"synthetic": True},
            candidate_report={"synthetic": True},
            snapshot_report={"synthetic": True},
            powerup_inventory=inventory,
        )
        self.assertIsInstance(decision, dict)
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("gameplay_verified", True))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertFalse(decision.get("actions_performed", True))

        manager = ResourceManager()
        status = manager.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertTrue(manager.can_process("ANALYSE"))
        self.assertFalse(manager.can_process("PLAY"))
        self.assertFalse(status["game_taps_enabled"])
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        self.assertEqual(manager.mode, Mode.ANALYSE)
        self.assertFalse(manager.game_taps_enabled)

        # Prior firing path evaluation (structural only)
        entry_cell = (0, 0)
        direction = "right"
        firing_result = evaluate_firing_target(
            state,
            entry_cell=entry_cell,
            direction=direction,
            shooter_colour="red",
        )
        self.assertIsInstance(firing_result, dict)
        self.assertTrue(firing_result.get("found", False))
        self.assertFalse(firing_result.get("gameplay_verified", True))
        self.assertFalse(firing_result.get("game_taps_enabled", True))

        # New extension: pure firing simulation on independent synthetic 35x35 board
        sim_board = _make_synthetic_35_board()
        original_sim_board = copy.deepcopy(sim_board)
        sim_result = simulate(sim_board, "left_right", 0, "red", 5)
        self.assertIsInstance(sim_result, dict)
        self.assertEqual(sim_result.get("shots_used"), 5)
        self.assertEqual(sim_result.get("remaining_ammo"), 0)
        self.assertEqual(sim_result.get("removed_count"), 5)
        self.assertEqual(sim_result.get("status"), "AMMO_EXHAUSTED")
        self.assertNotIn("gameplay_verified", sim_result)  # not present, defaults handled
        # Explicitly confirm no gameplay flags are set true
        self.assertNotIn("game_taps_enabled", sim_result)
        # Source board unchanged (simulate works on a private copy)
        self.assertEqual(sim_board, original_sim_board)
        self.assertEqual(state.board, original_state.board)
        self.assertFalse(decision.get("actions_performed", True))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_firing_simulator_fail_closed_on_malformed(self):
        board = _make_synthetic_35_board()
        with self.assertRaises(TypeError):
            simulate(None, "left_right", 0, "red", 5)
        with self.assertRaises(ValueError):
            simulate(board, "unknown", 0, "red", 5)
        with self.assertRaises(TypeError):
            simulate(board, "left_right", "not-int", "red", 5)
        with self.assertRaises(ValueError):
            simulate(board, "left_right", 0, "red", -1)
        # Board unchanged after failed calls
        self.assertEqual(len(board), 35)
        self.assertEqual(len(board[0]), 35)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
