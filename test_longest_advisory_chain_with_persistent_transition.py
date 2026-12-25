#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → rgb_transition_audit.audit_rgb → board_transition_auditor.audit_transition → persistent_transition.persistent_transition.

Extends the longest pure in-memory advisory chain with persistent RGB-transition detection
across three synthetic incomplete observations (baseline + two later frames with a stable interior change).
Confirms structural results only (persistent_changes / status; tile_removals_verified=False,
board_transition_verified=False, game_taps_enabled=False), source data unchanged, no mutation of inputs,
fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from readiness_coordinator import assess as assess_readiness
from multi_batch_planner import simulate_batch_schedule
from shooter_order_planner import plan_orders
from colour_mapping_auditor import audit as audit_colour_mapping
from powerup_planner import evaluate_powerup_candidates
from ammo_reconciliation import validate_ammo_observation, reconcile_simulated_ammo
from observation_region_audit import audit_observation
from rgb_transition_audit import audit_rgb
from board_transition_auditor import audit_transition
from persistent_transition import persistent_transition
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


def _make_synthetic_state():
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-board-1",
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


def _make_synthetic_observation(variant="base"):
    board = [["red", "cyan"], ["red", "cyan"]]
    if variant == "changed":
        raw_rgb = [[[255, 0, 0], [0, 255, 255]], [[200, 50, 50], [0, 250, 250]]]
    else:
        raw_rgb = [[[255, 0, 0], [0, 255, 255]], [[250, 5, 5], [0, 250, 250]]]
    digest = "b" * 64 if variant == "changed" else "a" * 64
    return {
        "snapshot_id": "sha256:" + digest,
        "board_snapshot_id": "sha256:" + digest,
        "source_sha256": digest,
        "grid_size": [2, 2],
        "image_size": [100, 100],
        "bounds": [10, 10, 50, 50],
        "board": board,
        "raw_rgb": raw_rgb,
        "counts": {"red": 2, "cyan": 2},
        "gameplay_verified": False,
        "vision_classification_verified": False,
        "game_taps_enabled": False,
        "classifier_consistent_with_saved_rgb": True,
    }


class LongestAdvisoryChainPersistentTransitionTests(unittest.TestCase):
    def test_persistent_transition_advisory_extension(self):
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
            {"id": "synth-board-1", "colour": "red", "ammo": 2, "accessible": True}
        ]
        batches = [{"batch_id": 0, "shooters": ["synth-board-1"]}]
        mb_result = simulate_batch_schedule(
            shooter_records,
            batches,
            config=config,
        )
        self.assertIsInstance(mb_result, dict)
        self.assertTrue(mb_result.get("simulation_only", False))
        self.assertFalse(mb_result.get("timing_calibrated_to_game", True))

        order_result = plan_orders(state.board, [{"id": "synth-board-1", "colour": "red", "ammo": 2, "direction": "left_right", "lane": 0, "accessible": True}])
        self.assertIsInstance(order_result, dict)
        self.assertIn("orders_evaluated", order_result)
        self.assertFalse(order_result.get("gameplay_actions_performed", True))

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
                    "id": "synth-board-1",
                    "color": {
                        "name": "red",
                        "rgb": [255, 0, 0],
                    },
                }
            ]
        }
        mapping_data = {
            "mappings": {
                "synth-board-1": {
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
        self.assertFalse(cma_result.get("gameplay_verified", True))
        self.assertEqual(board_data, original_board_data)
        self.assertEqual(shooter_data, original_shooter_data)
        self.assertEqual(mapping_data, original_mapping_data)

        # Power-up candidates
        pu_result = evaluate_powerup_candidates(state, inventory)
        self.assertIsInstance(pu_result, dict)
        self.assertFalse(pu_result.get("game_action_performed", True))
        self.assertTrue(pu_result.get("inventory_unchanged", False))
        self.assertTrue(pu_result.get("state_unchanged", False))
        self.assertEqual(inventory.charges, original_inventory.charges)

        # Ammo observation validation (incomplete confirmation)
        observations = {
            "position_id": "bottom_synth",
            "capture_session_id": "synth",
            "board_snapshot_id": "synth",
            "observed_at": "2026-12-25T18:00:00+03:00",
            "ammo_verified_by_user": False,
        }
        original_observations = copy.deepcopy(observations)
        ammo_evidence = validate_ammo_observation("bottom_synth", 5, observations)
        self.assertIsInstance(ammo_evidence, dict)
        self.assertFalse(ammo_evidence.get("verified", True))
        self.assertEqual(observations, original_observations)

        recon = reconcile_simulated_ammo(10, 3, 7)
        self.assertTrue(recon.get("consistent", False))

        # Observation region audit on synthetic incomplete observation
        obs = _make_synthetic_observation()
        original_obs = copy.deepcopy(obs)
        region_report = audit_observation(obs)

        self.assertIsInstance(region_report, dict)
        self.assertIn("region_count", region_report)
        self.assertIn("integrity_checks", region_report)
        self.assertFalse(region_report.get("colour_truth_verified", True))
        self.assertFalse(region_report.get("shooter_mapping_verified", True))
        self.assertFalse(region_report.get("planning_authorized", True))
        self.assertFalse(region_report.get("gameplay_verified", True))
        self.assertFalse(region_report.get("game_taps_enabled", True))
        self.assertTrue(region_report["snapshot_id"].startswith("sha256:"))
        self.assertEqual(obs, original_obs)  # no mutation

        # RGB transition audit on two synthetic incomplete observations
        prev_obs = _make_synthetic_observation("base")
        curr_obs = _make_synthetic_observation("changed")
        original_prev = copy.deepcopy(prev_obs)
        original_curr = copy.deepcopy(curr_obs)

        rgb_report = audit_rgb(prev_obs, curr_obs, threshold=35.0)

        self.assertIsInstance(rgb_report, dict)
        self.assertIn("status", rgb_report)
        self.assertIn("changed_cells", rgb_report)
        self.assertGreaterEqual(rgb_report["changed_cells"], 1)
        self.assertFalse(rgb_report.get("visual_transition_verified", True))
        self.assertFalse(rgb_report.get("tile_removals_verified", True))
        self.assertFalse(rgb_report.get("game_taps_enabled", True))
        self.assertEqual(prev_obs, original_prev)  # no mutation
        self.assertEqual(curr_obs, original_curr)

        # New extension: board transition audit on synthetic boards (tile removal consistent with possible RGB change)
        before_board = [["red", "cyan"], ["red", "cyan"]]
        after_board = [["red", "cyan"], [None, "cyan"]]  # one interior tile removed
        original_before = copy.deepcopy(before_board)
        original_after = copy.deepcopy(after_board)

        transition_report = audit_transition(before_board, after_board)

        self.assertIsInstance(transition_report, dict)
        self.assertTrue(transition_report.get("valid", False))
        self.assertEqual(transition_report.get("removed"), 1)
        self.assertEqual(transition_report.get("added"), 0)
        self.assertEqual(transition_report.get("recoloured"), 0)
        self.assertEqual(transition_report.get("unchanged"), 3)
        # Note: audit_transition itself does not emit game_taps_enabled; the CLI path hard-codes it False
        self.assertEqual(before_board, original_before)  # no mutation
        self.assertEqual(after_board, original_after)

        # New extension: persistent transition detection across three synthetic incomplete observations
        baseline_obs = _make_synthetic_observation("base")
        first_obs = _make_synthetic_observation("changed")
        # Second frame similar to first (stable change) so it counts as persistent
        second_obs = _make_synthetic_observation("changed")
        second_obs["raw_rgb"] = [[[255, 0, 0], [0, 255, 255]], [[200, 50, 50], [0, 250, 250]]]  # identical to changed
        original_baseline = copy.deepcopy(baseline_obs)
        original_first = copy.deepcopy(first_obs)
        original_second = copy.deepcopy(second_obs)

        pt_report = persistent_transition(baseline_obs, first_obs, second_obs, threshold=35.0, stability=20.0)

        self.assertIsInstance(pt_report, dict)
        self.assertIn("persistent_changes", pt_report)
        self.assertIn("status", pt_report)
        self.assertGreaterEqual(pt_report["persistent_changes"], 1)
        self.assertFalse(pt_report.get("tile_removals_verified", True))
        self.assertFalse(pt_report.get("board_transition_verified", True))
        self.assertFalse(pt_report.get("game_taps_enabled", True))
        self.assertEqual(baseline_obs, original_baseline)  # no mutation
        self.assertEqual(first_obs, original_first)
        self.assertEqual(second_obs, original_second)

        # No mutation of source state or inventory
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(inventory.charges, original_inventory.charges)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_persistent_transition_fail_closed_on_malformed(self):
        with self.assertRaises(TypeError):
            persistent_transition(None, {}, {})
        with self.assertRaises(TypeError):
            persistent_transition({}, None, {})
        with self.assertRaises(TypeError):
            persistent_transition({}, {}, None)
        with self.assertRaises(ValueError):
            persistent_transition({}, {}, {})  # missing required fields / RGB

        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
