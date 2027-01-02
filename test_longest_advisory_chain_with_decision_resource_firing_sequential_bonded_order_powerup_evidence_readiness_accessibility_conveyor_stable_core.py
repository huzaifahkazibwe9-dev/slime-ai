#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → conveyor_consistency_auditor.build_consistency_report → stable_core_auditor.audit_pair.

Extends the longest pure in-memory advisory chain with pure stable-core pair audit on synthetic image arrays after conveyor consistency audit.
Confirms structural results only (core_cells_checked/core_changed_cells present; no stable_core_verified or gameplay claims; inputs unchanged),
no mutation of inputs, fail-closed on malformed inputs (TypeError/ValueError), and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

import numpy as np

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
from conveyor_consistency_auditor import build_consistency_report
from stable_core_auditor import audit_pair, BOARD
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


def _make_synthetic_timeline():
    return {
        "sequence": ["bottom", "right", "top", "left"],
        "snapshots": [
            {"side": "bottom", "white_candidate": {"position_id": "bottom_1", "ammo": 2}},
            {"side": "right", "white_candidate": {"position_id": "right_2", "ammo": 2}},
            {"side": "top", "white_candidate": {"position_id": "top_2", "ammo": 1}},
            {"side": "left", "white_candidate": {"position_id": "left_1", "ammo": 1}},
        ],
        "sequence_confirmed_by_user": False,
        "timestamps_known": False,
    }


def _make_synthetic_original():
    return {
        "bottom_1": {"ammo": 2, "colour": "white"},
        "right_2": {"ammo": 2, "colour": "white"},
        "top_2": {"ammo": 1, "colour": "white"},
        "left_1": {"ammo": 1, "colour": "white"},
    }


class LongestAdvisoryChainDecisionResourceFiringSequentialBondedOrderPowerupEvidenceReadinessAccessibilityConveyorStableCoreTests(unittest.TestCase):
    def test_decision_resource_firing_sequential_bonded_order_powerup_evidence_readiness_accessibility_conveyor_stable_core_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior steps (structural only) — abbreviated; full chain covered by prior tests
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
        self.assertFalse(decision.get("gameplay_verified", True))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        manager = ResourceManager()
        manager.set_mode("ANALYSE")
        self.assertTrue(manager.can_process("ANALYSE"))
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        self.assertFalse(main.GAME_TAPS_ENABLED)

        entry_cell = (0, 0)
        direction = "right"
        firing = evaluate_firing_target(state, entry_cell, direction, shooter_colour="red")
        self.assertIsInstance(firing, dict)
        self.assertFalse(firing.get("gameplay_verified", True))
        self.assertEqual(state.board, original_board)

        big_board = [["red"] * 35 for _ in range(35)]
        original_big = [row[:] for row in big_board]
        sim = simulate(big_board, "left_right", 0, "red", 1)
        self.assertIsInstance(sim, dict)
        self.assertEqual(big_board, original_big)

        seq = simulate_sequence(big_board, [{"colour": "red", "ammo": 1, "direction": "left_right", "lane": 0}])
        self.assertIsInstance(seq, dict)
        self.assertFalse(seq.get("gameplay_actions_performed", True))
        self.assertEqual(big_board, original_big)

        bonded_state = _make_synthetic_bonded_state()
        original_bonded_board = copy.deepcopy(bonded_state.board)
        bonded = simulate_bonded_group(bonded_state, "synth-bond-A")
        self.assertIsInstance(bonded, dict)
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
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertEqual(ready_state.board, original_ready.board)

        access_state = _make_synthetic_state()
        original_access = copy.deepcopy(access_state)
        access_result = audit_accessibility(access_state)
        self.assertIsInstance(access_result, dict)
        self.assertFalse(access_result.get("evidence_verified", True))
        self.assertFalse(access_result.get("game_taps_enabled", True))
        self.assertEqual(access_state.board, original_access.board)

        # Prior: pure conveyor consistency audit on independent synthetic data
        timeline = _make_synthetic_timeline()
        original_obs = _make_synthetic_original()
        original_timeline = copy.deepcopy(timeline)
        original_obs_copy = copy.deepcopy(original_obs)
        report = build_consistency_report(timeline, original_obs)
        self.assertIsInstance(report, dict)
        self.assertIn("report_type", report)
        self.assertEqual(report.get("report_type"), "conveyor_consistency_audit")
        self.assertIn("overall_status", report)
        self.assertIn("errors", report)
        self.assertFalse(report.get("identity_verified", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertEqual(timeline, original_timeline)
        self.assertEqual(original_obs, original_obs_copy)

        # New extension: pure stable-core pair audit on synthetic image arrays
        # audit_pair requires HxWx3 arrays large enough to cover BOARD crop bounds.
        min_h, min_w = BOARD[3], BOARD[2]  # y2, x2
        img_a = np.zeros((min_h + 10, min_w + 10, 3), dtype=np.int16)
        img_b = img_a.copy()
        # Introduce a small core-region difference (inside BOARD crop)
        img_b[BOARD[1] + 50, BOARD[0] + 50] = [40, 0, 0]
        original_a = img_a.copy()
        original_b = img_b.copy()
        core_result = audit_pair(img_a, img_b)
        self.assertIsInstance(core_result, dict)
        self.assertIn("core_cells_checked", core_result)
        self.assertIn("core_changed_cells", core_result)
        self.assertIn("perimeter_changed_cells", core_result)
        self.assertIn("core_mean_rgb_difference", core_result)
        self.assertNotIn("stable_core_verified", core_result)
        self.assertFalse(core_result["gameplay_verified"])
        self.assertFalse(core_result["live_execution_allowed"])
        self.assertFalse(core_result["game_taps_enabled"])
        self.assertFalse(core_result["board_transition_verified"])
        self.assertNotIn("planning_authorized", core_result)
        # Source arrays must not be mutated
        self.assertTrue(np.array_equal(img_a, original_a))
        self.assertTrue(np.array_equal(img_b, original_b))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_stable_core_fail_closed_on_malformed(self):
        min_h, min_w = BOARD[3], BOARD[2]
        good = np.zeros((min_h + 5, min_w + 5, 3), dtype=np.int16)
        original = good.copy()
        with self.assertRaises(TypeError):
            audit_pair(None, good)
        with self.assertRaises(TypeError):
            audit_pair(good, None)
        with self.assertRaises(TypeError):
            audit_pair("not-an-array", good)
        with self.assertRaises(ValueError):
            # Wrong channel count
            bad_ch = np.zeros((min_h + 5, min_w + 5, 1), dtype=np.int16)
            audit_pair(bad_ch, bad_ch)
        with self.assertRaises(ValueError):
            # Too small to cover BOARD bounds
            small = np.zeros((100, 100, 3), dtype=np.int16)
            audit_pair(small, small)
        with self.assertRaises(ValueError):
            other = np.zeros((min_h + 20, min_w + 20, 3), dtype=np.int16)
            audit_pair(good, other)  # shape mismatch
        # Inputs unchanged after failed calls
        self.assertTrue(np.array_equal(good, original))
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
