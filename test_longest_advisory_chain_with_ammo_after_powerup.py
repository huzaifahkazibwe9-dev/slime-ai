#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → colour_mapping_auditor.audit → powerup_planner.evaluate_powerup_candidates → ammo_reconciliation.validate_ammo_observation / reconcile_simulated_ammo.

Extends the longest pure in-memory advisory chain with ammunition observation
validation and simulated-ammo reconciliation on synthetic incomplete records.
Confirms structural results only (verified=False without explicit human confirmation,
consistent only when math matches), source data unchanged, no mutation of inputs,
fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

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
from ammo_reconciliation import validate_ammo_observation, reconcile_simulated_ammo
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-ammo-1",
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


class LongestAdvisoryChainAmmoAfterPowerupTests(unittest.TestCase):
    def test_ammo_advisory_extension(self):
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
            {"id": "synth-ammo-1", "color": "red", "ammo": 2, "accessible": True}
        ]
        batches = [{"batch_id": 0, "shooters": ["synth-ammo-1"]}]
        mb_result = simulate_batch_schedule(
            shooter_records,
            batches,
            storage_occupied=0,
            config=config,
            allow_storage_reactivation=False,
        )
        self.assertIsInstance(mb_result, dict)
        self.assertTrue(mb_result.get("simulation_only", False))
        self.assertFalse(mb_result.get("timing_calibrated_to_game", True))

        mbc_result = plan_multi_batch_candidates(
            state,
            max_candidates=10,
            config=config,
        )
        self.assertIsInstance(mbc_result, dict)
        self.assertFalse(mbc_result.get("evidence_verified", True))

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
                    "id": "synth-ammo-1",
                    "color": {
                        "name": "red",
                        "rgb": [255, 0, 0],
                    },
                }
            ]
        }
        mapping_data = {
            "mappings": {
                "synth-ammo-1": {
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
        self.assertEqual(board_data, original_board_data)
        self.assertEqual(shooter_data, original_shooter_data)
        self.assertEqual(mapping_data, original_mapping_data)

        # Power-up candidate evaluation
        pu_result = evaluate_powerup_candidates(state, inventory)
        self.assertIsInstance(pu_result, dict)
        self.assertFalse(pu_result.get("game_action_performed", True))
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(inventory.gold, original_inventory.gold)

        # New extension: ammo observation validation on synthetic incomplete data
        # (no explicit human confirmation → verified=False)
        observations = {
            "position_id": "bottom_synth",
            "capture_session_id": "synthetic-offline-not-a-game-capture",
            "board_snapshot_id": "synthetic-board-ammo",
            "observed_at": "2026-12-25T18:00:00+03:00",
            "ammo_verified_by_user": False,  # explicit incomplete
        }
        original_observations = copy.deepcopy(observations)
        ammo_evidence = validate_ammo_observation("bottom_synth", 5, observations)
        self.assertIsInstance(ammo_evidence, dict)
        self.assertFalse(ammo_evidence.get("verified", True))
        self.assertFalse(ammo_evidence["checks"]["explicit_user_confirmation"])
        self.assertTrue(ammo_evidence["checks"]["ammo_is_non_negative_integer"])
        self.assertEqual(ammo_evidence["ammo"], 5)
        self.assertEqual(observations, original_observations)

        # Simulated ammo reconciliation (advisory math only)
        recon = reconcile_simulated_ammo(10, 3, 7)
        self.assertIsInstance(recon, dict)
        self.assertTrue(recon.get("consistent", False))
        self.assertEqual(recon.get("status"), "RECONCILED")
        self.assertEqual(recon.get("expected_remaining"), 7)

        mismatch = reconcile_simulated_ammo(10, 3, 6)
        self.assertFalse(mismatch.get("consistent", True))
        self.assertEqual(mismatch.get("status"), "AMMUNITION_DELTA_MISMATCH")

        # No mutation of source state or inventory
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(inventory.charges, original_inventory.charges)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_ammo_fail_closed_on_malformed(self):
        observations = {
            "position_id": "bottom_synth",
            "capture_session_id": "synth",
            "board_snapshot_id": "synth",
            "observed_at": "2026-12-25T18:00:00+03:00",
            "ammo_verified_by_user": False,
        }
        with self.assertRaises(TypeError):
            validate_ammo_observation(None, 5, observations)
        with self.assertRaises(TypeError):
            validate_ammo_observation("bottom_synth", 5, None)

        # Negative or non-int ammo yields unverified (advisory fail-closed)
        neg = validate_ammo_observation("bottom_synth", -1, observations)
        self.assertFalse(neg["verified"])
        self.assertIsNone(neg["ammo"])

        # reconcile returns INVALID on bad types (advisory fail-closed)
        invalid_recon = reconcile_simulated_ammo(None, 3, 7)
        self.assertFalse(invalid_recon["consistent"])
        self.assertEqual(invalid_recon["status"], "INVALID_AMMUNITION_COUNTS")


if __name__ == "__main__":
    unittest.main()
