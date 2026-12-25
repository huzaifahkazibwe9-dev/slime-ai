#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → shooter_order_planner.plan_orders → colour_mapping_auditor.audit → powerup_planner.evaluate_powerup_candidates.

Extends the longest pure in-memory advisory chain with power-up candidate evaluation
on a synthetic incomplete GameState and PowerUpInventory.
Confirms structural results only (eligible may be False under incomplete evidence,
game_action_performed=False, state/inventory unchanged), source data unchanged,
no mutation of inputs, fail-closed on malformed inputs, and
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
from colour_mapping_auditor import audit as audit_colour_mapping
from powerup_planner import evaluate_powerup_candidates
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-pu-1",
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


class LongestAdvisoryChainPowerupAfterColourTests(unittest.TestCase):
    def test_powerup_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior steps (structural references only; keep the chain continuous)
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
        original_inventory = copy.deepcopy(inventory)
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

        # Intermediate multi-batch and shooter-order (structural)
        shooter_records = [
            {"id": "synth-pu-1", "color": "red", "ammo": 2, "accessible": True}
        ]
        batches = [{"batch_id": 0, "shooters": ["synth-pu-1"]}]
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

        synthetic_board = [["red", "cyan"], ["red", "cyan"]]
        synthetic_shooters = [
            {
                "id": "synth-pu-1",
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
        self.assertEqual(synthetic_board, original_synth_board)

        # Colour-mapping audit on synthetic incomplete RGB data
        board_data = {
            "board": [["red", "cyan"], ["red", "cyan"]],
            "raw_rgb": [
                [[255, 0, 0], [0, 255, 255]],
                [[250, 5, 5], [0, 250, 250]],
            ],
            "grid_size": [2, 2],
        }
        shooter_data = {
            "visible_shooters": [
                {
                    "id": "synth-pu-1",
                    "color": {
                        "name": "red",
                        "rgb": [255, 0, 0],
                    },
                }
            ]
        }
        mapping_data = {
            "mappings": {
                "synth-pu-1": {
                    "board_colour": "red",
                    "status": "unverified",
                }
            }
        }
        original_board_data = copy.deepcopy(board_data)
        original_shooter_data = copy.deepcopy(shooter_data)
        original_mapping_data = copy.deepcopy(mapping_data)

        cma_result = audit_colour_mapping(board_data, shooter_data, mapping_data)

        self.assertIsInstance(cma_result, dict)
        self.assertIn("method", cma_result)
        self.assertIn("results", cma_result)
        self.assertFalse(cma_result.get("gameplay_verified", True))
        self.assertFalse(cma_result.get("gameplay_taps_enabled", True))
        self.assertIsInstance(cma_result["results"], list)
        if cma_result["results"]:
            self.assertFalse(cma_result["results"][0].get("verified", True))

        # No mutation of source data
        self.assertEqual(board_data, original_board_data)
        self.assertEqual(shooter_data, original_shooter_data)
        self.assertEqual(mapping_data, original_mapping_data)

        # New extension: power-up candidate evaluation on synthetic incomplete state
        pu_result = evaluate_powerup_candidates(state, inventory)
        self.assertIsInstance(pu_result, dict)
        self.assertFalse(pu_result.get("game_action_performed", True))
        self.assertTrue(pu_result.get("state_unchanged", False) or pu_result.get("eligible") is False)
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(inventory.gold, original_inventory.gold)
        self.assertEqual(inventory.charges, original_inventory.charges)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_powerup_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        inventory = PowerUpInventory(gold=10, prices={"dragon_roar": 5}, charges={"dragon_roar": 1})
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(None, inventory)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(state, None)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(state, inventory, hidden_board_circles="not-a-list")


if __name__ == "__main__":
    unittest.main()
