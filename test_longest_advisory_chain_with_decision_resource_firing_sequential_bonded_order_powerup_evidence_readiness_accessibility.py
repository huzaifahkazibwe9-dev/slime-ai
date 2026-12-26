#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → readiness_coordinator.assess → accessibility_auditor.audit_accessibility.

Extends the longest pure in-memory advisory chain with pure accessibility audit on a synthetic GameState after readiness assessment.
Confirms structural results only (groups_checked present; eligible_groups may be 0 on synthetic data; all verification/live flags remain False; source state unchanged),
no mutation of inputs, fail-closed on malformed inputs (TypeError), and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from conveyor_simulator import SimulatorConfig
from firing_evaluator import evaluate_firing_target
from firing_simulator import simulate
from sequential_firing_simulator import simulate_sequence
from bonded_group_simulator import simulate_bonded_group
from shooter_order_planner import plan_orders
from powerup_planner import evaluate_powerup_candidates
from evidence_coordinator import audit_transition
from readiness_coordinator import assess
from accessibility_auditor import audit_accessibility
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


def _make_synthetic_small_board():
    return [["red", "cyan", None], ["red", "cyan", "red"]]


def _make_synthetic_bonded_state():
    # Minimal synthetic bonded group of two accessible shooters of the same colour.
    a = Shooter(
        id="synth-bond-A",
        color="red",
        ammo=2,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    b = Shooter(
        id="synth-bond-B",
        color="red",
        ammo=2,
        direction="right",
        x=-1,
        y=1,
        accessible=True,
    )
    a.bonded_ids = ["synth-bond-B"]
    b.bonded_ids = ["synth-bond-A"]
    board = [["red", "cyan"], ["red", "red"]]
    state = GameState(board=board, shooters={a.id: a, b.id: b})
    state.colour_mappings_verified = False
    return state


class LongestAdvisoryChainDecisionResourceFiringSequentialBondedOrderPowerupEvidenceReadinessAccessibilityTests(unittest.TestCase):
    def test_decision_resource_firing_sequential_bonded_order_powerup_evidence_readiness_accessibility_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior steps (structural only) — abbreviated to the last few for length, but full chain is covered by prior tests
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
            planning_report={"planning_evidence_verified": False, "eligible_scenarios": 0},
            powerup_inventory=inventory,
        )
        self.assertIsInstance(decision, dict)
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("gameplay_verified", True))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertFalse(decision.get("actions_performed", True))
        self.assertEqual(state.board, original_board)

        manager = ResourceManager()
        self.assertEqual(manager.mode, Mode.IDLE)
        manager.set_mode("ANALYSE")
        self.assertTrue(manager.can_process("ANALYSE"))
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        self.assertFalse(main.GAME_TAPS_ENABLED)

        entry_cell = (0, 0)
        direction = "right"
        firing = evaluate_firing_target(state, entry_cell, direction, shooter_colour="red")
        self.assertIsInstance(firing, dict)
        self.assertIn("found", firing)
        self.assertFalse(firing.get("gameplay_verified", True))
        self.assertEqual(state.board, original_board)

        big_board = [["red"] * 35 for _ in range(35)]
        original_big = [row[:] for row in big_board]
        sim = simulate(big_board, "left_right", 0, "red", 1)
        self.assertIsInstance(sim, dict)
        self.assertIn("status", sim)
        self.assertEqual(big_board, original_big)

        seq = simulate_sequence(big_board, [{"colour": "red", "ammo": 1, "direction": "left_right", "lane": 0}])
        self.assertIsInstance(seq, dict)
        self.assertFalse(seq.get("gameplay_actions_performed", True))
        self.assertEqual(big_board, original_big)

        bonded_state = _make_synthetic_bonded_state()
        original_bonded_board = copy.deepcopy(bonded_state.board)
        bonded = simulate_bonded_group(bonded_state, "synth-bond-A")
        self.assertIsInstance(bonded, dict)
        self.assertIn(bonded.get("status"), ("SIMULATED", "GROUP_NOT_SELECTABLE"))
        self.assertFalse(bonded.get("game_taps_enabled", True))
        self.assertEqual(bonded_state.board, original_bonded_board)

        order_board = _make_synthetic_small_board()
        original_order_board = copy.deepcopy(order_board)
        order_shooters = [
            {
                "id": "synth-order-1",
                "direction": "left_right",
                "lane": 0,
                "colour": "red",
                "ammo": 2,
            },
        ]
        order_result = plan_orders(order_board, order_shooters, conveyor_capacity=5)
        self.assertIsInstance(order_result, dict)
        self.assertFalse(order_result.get("gameplay_actions_performed", True))
        self.assertEqual(order_board, original_order_board)

        power_state = _make_synthetic_state()
        original_power_state = copy.deepcopy(power_state)
        inventory = PowerUpInventory(gold=100, charges={"angel_slime": 1}, prices={"angel_slime": 50})
        original_inventory = copy.deepcopy(inventory)
        power_result = evaluate_powerup_candidates(power_state, inventory)
        self.assertIsInstance(power_result, dict)
        self.assertIn("candidates", power_result)
        self.assertFalse(power_result.get("game_action_performed", True))
        self.assertEqual(power_state.board, original_power_state.board)
        self.assertEqual(inventory.gold, original_inventory.gold)

        prev_board = [["red"] * 5 for _ in range(5)]
        curr_board = [row[:] for row in prev_board]
        curr_board[2][2] = "blue"
        original_prev = copy.deepcopy(prev_board)
        original_curr = copy.deepcopy(curr_board)
        transition = audit_transition(prev_board, curr_board)
        self.assertIsInstance(transition, dict)
        self.assertIn("status", transition)
        self.assertFalse(transition.get("transition_verified", True))
        self.assertFalse(transition.get("game_taps_enabled", True))
        self.assertEqual(prev_board, original_prev)
        self.assertEqual(curr_board, original_curr)

        ready_state = _make_synthetic_state()
        original_ready = copy.deepcopy(ready_state)
        dummy_audit = {"initial_occupancy_user_confirmed": False, "colour_classification_verified": False}
        dummy_calibration = {}
        dummy_identity = {"identity_verified": False}
        dummy_firing = {"actual_firing_verified": False}
        readiness = assess(ready_state, dummy_audit, dummy_calibration, dummy_identity, dummy_firing)
        self.assertIsInstance(readiness, dict)
        self.assertIn("checks", readiness)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertEqual(ready_state.board, original_ready.board)

        # New extension: pure accessibility audit on independent synthetic GameState
        access_state = _make_synthetic_state()
        original_access = copy.deepcopy(access_state)
        access_result = audit_accessibility(access_state)
        self.assertIsInstance(access_result, dict)
        self.assertIn("groups_checked", access_result)
        self.assertIn("eligible_groups", access_result)
        self.assertIn("results", access_result)
        self.assertFalse(access_result.get("evidence_verified", True))
        self.assertFalse(access_result.get("live_execution_allowed", True))
        self.assertFalse(access_result.get("gameplay_actions_performed", True))
        self.assertFalse(access_result.get("game_taps_enabled", True))
        self.assertEqual(access_state.board, original_access.board)
        self.assertEqual(access_state.remaining_pixels, original_access.remaining_pixels)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_accessibility_audit_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        original_board = copy.deepcopy(state.board)
        with self.assertRaises(TypeError):
            audit_accessibility(None)
        with self.assertRaises(TypeError):
            audit_accessibility(state, observations="not-a-dict")
        with self.assertRaises(TypeError):
            audit_accessibility("not-a-state")
        # State unchanged after failed calls
        self.assertEqual(state.board, original_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
