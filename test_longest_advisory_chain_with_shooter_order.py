#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → multi_batch_candidate_planner.plan_multi_batch_candidates → shooter_order_planner.plan_orders.

Extends the longest pure in-memory advisory chain with shooter-order planning
on synthetic incomplete board and shooter records.
Confirms structural results only (orders_evaluated present, best_score structural,
no live execution claimed), source data unchanged, all verification flags remain
false, no mutation of inputs, fail-closed on malformed inputs, and
GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from readiness_coordinator import assess as assess_readiness
from multi_batch_planner import simulate_batch_schedule
from multi_batch_candidate_planner import plan_multi_batch_candidates
from shooter_order_planner import plan_orders
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-sop-1",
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


class LongestAdvisoryChainShooterOrderTests(unittest.TestCase):
    def test_shooter_order_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior steps (structural references only)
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

        inventory = PowerUpInventory(gold=10, prices={"dragon_roar": 5}, charges={"dragon_roar": 1})
        decision_result = plan_next_decision(
            state,
            planning_report={"synthetic": True, "evidence_verified": False},
            identity_audit={"synthetic": True},
            candidate_report={"synthetic": True},
            snapshot_report={"synthetic": True},
            powerup_inventory=inventory,
        )
        self.assertIsInstance(decision_result, dict)
        self.assertFalse(decision_result.get("gameplay_verified", True))
        self.assertFalse(decision_result.get("game_taps_enabled", True))

        readiness = assess_readiness(
            state,
            audit={"synthetic": True},
            calibration={"synthetic": True},
            identity={"synthetic": True},
            firing={"synthetic": True},
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("diagnostic_ready", True))
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        # Intermediate multi-batch simulation and candidate planning (structural)
        shooter_records = [
            {"id": "synth-sop-1", "color": "red", "ammo": 2, "accessible": True}
        ]
        batches = [{"batch_id": 0, "shooters": ["synth-sop-1"]}]
        mb_result = simulate_batch_schedule(
            shooter_records,
            batches,
            storage_occupied=0,
            config=config,
            allow_storage_reactivation=False,
        )
        self.assertIsInstance(mb_result, dict)
        self.assertTrue(mb_result.get("simulation_only", False))

        mbc_result = plan_multi_batch_candidates(
            state,
            max_candidates=10,
            config=config,
        )
        self.assertIsInstance(mbc_result, dict)
        self.assertFalse(mbc_result.get("evidence_verified", True))

        # New extension: shooter-order planning on synthetic board and shooters
        synthetic_board = [["red", "cyan"], ["red", "cyan"]]
        synthetic_shooters = [
            {
                "id": "synth-sop-1",
                "direction": "left_right",
                "lane": 0,
                "colour": "red",
                "ammo": 2,
            }
        ]
        original_synth_board = copy.deepcopy(synthetic_board)
        sop_result = plan_orders(
            synthetic_board,
            synthetic_shooters,
            conveyor_capacity=2,
        )

        self.assertIsInstance(sop_result, dict)
        self.assertIn("orders_evaluated", sop_result)
        self.assertIn("best_score", sop_result)
        self.assertIn("groups_searched", sop_result)
        # Incomplete synthetic data should not claim verified gameplay or live execution.
        # The function does not emit these flags; absence means no claim of verification.
        self.assertNotIn("gameplay_verified", sop_result)
        self.assertNotIn("game_taps_enabled", sop_result)
        self.assertNotIn("live_execution_allowed", sop_result)

        # No mutation of source data
        self.assertEqual(synthetic_board, original_synth_board)
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_shooter_order_fail_closed_on_malformed(self):
        with self.assertRaises(TypeError):
            plan_orders(None, [])
        with self.assertRaises(TypeError):
            plan_orders([["red"]], "not-a-list")
        with self.assertRaises(TypeError):
            plan_orders([["red"]], [{"id": "x", "direction": "right", "lane": 0, "colour": "red", "ammo": 1}], conveyor_capacity=0)


if __name__ == "__main__":
    unittest.main()
