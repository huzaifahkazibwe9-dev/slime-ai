#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → capacity_aware_evolving_planner → decision_planner.plan_next_decision → resource_manager.ResourceManager → firing_evaluator.evaluate_firing_target → firing_simulator.simulate → sequential_firing_simulator.simulate_sequence → bonded_group_simulator.simulate_bonded_group → shooter_order_planner.plan_orders → powerup_planner.evaluate_powerup_candidates → evidence_coordinator.audit_transition.

Extends the longest pure in-memory advisory chain with pure board-transition audit on independent synthetic boards after power-up evaluation.
Confirms structural results only (status present; transition_verified/tile_removals_verified/game_taps_enabled remain False; source boards unchanged),
no mutation of inputs, fail-closed on malformed inputs (TypeError/ValueError), and GAME_TAPS_ENABLED remains False.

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


class LongestAdvisoryChainDecisionResourceFiringSequentialBondedOrderPowerupEvidenceTests(unittest.TestCase):
    def test_decision_resource_firing_sequential_bonded_order_advisory_extension(self):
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
        self.assertFalse(manager.can_process("ANALYSE"))
        manager.set_mode("ANALYSE")
        self.assertEqual(manager.mode, Mode.ANALYSE)
        self.assertTrue(manager.can_process("ANALYSE"))
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        self.assertFalse(manager.can_process("PLAY"))
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Synthetic entry from left side of 2x2 board, direction right
        entry_cell = (0, 0)
        direction = "right"
        firing = evaluate_firing_target(state, entry_cell, direction, shooter_colour="red")
        self.assertIsInstance(firing, dict)
        self.assertIn("found", firing)
        self.assertFalse(firing.get("gameplay_verified", True))
        self.assertFalse(firing.get("live_execution_allowed", True))
        self.assertFalse(firing.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        # Pure firing simulation requires 35x35 board of colour labels
        big_board = [["red"] * 35 for _ in range(35)]
        original_big = [row[:] for row in big_board]
        sim = simulate(big_board, "left_right", 0, "red", 1)
        self.assertIsInstance(sim, dict)
        self.assertIn("status", sim)
        self.assertIn("shots_used", sim)
        # Pure simulation does not claim actions were performed on the original
        self.assertIsNone(sim.get("gameplay_actions_performed"))
        self.assertEqual(big_board, original_big)
        self.assertEqual(state.board, original_board)

        # Sequential also requires 35x35
        seq = simulate_sequence(big_board, [{"colour": "red", "ammo": 1, "direction": "left_right", "lane": 0}])
        self.assertIsInstance(seq, dict)
        self.assertIn("shooters_simulated", seq)
        self.assertFalse(seq.get("gameplay_actions_performed", True))
        self.assertEqual(big_board, original_big)
        self.assertEqual(state.board, original_board)

        bonded_state = _make_synthetic_bonded_state()
        original_bonded_board = copy.deepcopy(bonded_state.board)
        bonded = simulate_bonded_group(bonded_state, "synth-bond-A")
        self.assertIsInstance(bonded, dict)
        self.assertIn(bonded.get("status"), ("SIMULATED", "GROUP_NOT_SELECTABLE"))
        self.assertFalse(bonded.get("gameplay_verified", True))
        self.assertFalse(bonded.get("live_execution_allowed", True))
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
            {
                "id": "synth-order-2",
                "direction": "top_down",
                "lane": 1,
                "colour": "cyan",
                "ammo": 1,
            },
        ]
        order_result = plan_orders(order_board, order_shooters, conveyor_capacity=5)
        self.assertIsInstance(order_result, dict)
        self.assertGreaterEqual(order_result.get("groups_searched", 0), 1)
        self.assertGreaterEqual(order_result.get("orders_evaluated", 0), 1)
        self.assertIsInstance(order_result.get("best_score"), list)
        self.assertFalse(order_result.get("gameplay_actions_performed", True))
        self.assertEqual(order_board, original_order_board)

        # New extension: read-only power-up candidate evaluation on independent synthetic GameState
        power_state = _make_synthetic_state()
        original_power_state = copy.deepcopy(power_state)
        inventory = PowerUpInventory(gold=100, charges={"angel_slime": 1}, prices={"angel_slime": 50})
        original_inventory = copy.deepcopy(inventory)
        power_result = evaluate_powerup_candidates(power_state, inventory)
        self.assertIsInstance(power_result, dict)
        self.assertIn("candidates", power_result)
        self.assertIsInstance(power_result.get("candidates"), list)
        self.assertFalse(power_result.get("game_action_performed", True))
        # State and inventory unchanged
        self.assertEqual(power_state.board, original_power_state.board)
        self.assertEqual(inventory.gold, original_inventory.gold)
        self.assertEqual(inventory.charges, original_inventory.charges)
        self.assertEqual(order_board, original_order_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # New extension: pure board-transition audit on independent synthetic boards
        # Larger boards to satisfy edge-width geometry (EDGE_WIDTH=2 requires >=5x5)
        prev_board = [["red"] * 5 for _ in range(5)]
        curr_board = [row[:] for row in prev_board]
        curr_board[2][2] = "blue"  # one interior change
        original_prev = copy.deepcopy(prev_board)
        original_curr = copy.deepcopy(curr_board)
        transition = audit_transition(prev_board, curr_board)
        self.assertIsInstance(transition, dict)
        self.assertIn("status", transition)
        self.assertFalse(transition.get("transition_verified", True))
        self.assertFalse(transition.get("tile_removals_verified", True))
        self.assertFalse(transition.get("game_taps_enabled", True))
        self.assertEqual(prev_board, original_prev)
        self.assertEqual(curr_board, original_curr)
        self.assertEqual(power_state.board, original_power_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_bonded_simulator_fail_closed_on_malformed(self):
        bonded_state = _make_synthetic_bonded_state()
        original_board = copy.deepcopy(bonded_state.board)
        with self.assertRaises(TypeError):
            simulate_bonded_group(None, "synth-bond-A")
        with self.assertRaises(TypeError):
            simulate_bonded_group(bonded_state, None)
        with self.assertRaises(TypeError):
            simulate_bonded_group(bonded_state, "")
        with self.assertRaises(ValueError):
            simulate_bonded_group(bonded_state, "UNKNOWN-SHOOTER")
        # State unchanged after failed calls
        self.assertEqual(bonded_state.board, original_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_order_planner_fail_closed_on_malformed(self):
        board = _make_synthetic_small_board()
        original_board = copy.deepcopy(board)
        shooters = [{"id": "ok", "direction": "left_right", "lane": 0, "colour": "red", "ammo": 1}]
        with self.assertRaises(TypeError):
            plan_orders(None, shooters)
        with self.assertRaises(TypeError):
            plan_orders(board, None)
        with self.assertRaises(TypeError):
            plan_orders(board, shooters, conveyor_capacity=True)
        with self.assertRaises((TypeError, ValueError)):
            plan_orders(board, [])
        # Board unchanged after failed calls
        self.assertEqual(board, original_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_powerup_evaluator_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        original_board = copy.deepcopy(state.board)
        inventory = PowerUpInventory(gold=0)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(None, inventory)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(state, None)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(state, inventory, hidden_board_circles="not-a-list")
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(state, inventory, observed_extra_slots=True)
        # State unchanged after failed calls
        self.assertEqual(state.board, original_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_evidence_audit_fail_closed_on_malformed(self):
        board = [["red", "cyan"], ["red", "cyan"]]
        original = copy.deepcopy(board)
        with self.assertRaises(TypeError):
            audit_transition(None, board)
        with self.assertRaises(TypeError):
            audit_transition(board, None)
        with self.assertRaises(ValueError):
            audit_transition([], board)
        with self.assertRaises(ValueError):
            audit_transition(board, [["red"]])
        # Boards unchanged after failed calls
        self.assertEqual(board, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
