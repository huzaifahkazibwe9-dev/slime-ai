#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → multi_batch_planner.simulate_batch_schedule → multi_batch_candidate_planner.plan_multi_batch_candidates.

Extends the longest pure in-memory advisory chain with capacity-aware multi-batch
candidate search on a synthetic incomplete GameState.
Confirms structural results only (evidence_verified/live flags false,
candidate report is advisory), source state unchanged, all verification flags
remain false, no mutation of inputs, fail-closed on malformed inputs, and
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
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter + group.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-mbc-1",
        color="red",
        ammo=2,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
        group_id="synth-g1",
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class LongestAdvisoryChainMultiBatchCandidatesTests(unittest.TestCase):
    def test_multi_batch_candidates_advisory_extension(self):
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

        inventory = PowerUpInventory(
            gold=10, prices={"dragon_roar": 5}, charges={"dragon_roar": 1}
        )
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

        # Prior multi-batch schedule simulation on synthetic records
        shooter_records = [
            {"id": "synth-mbc-1", "color": "red", "ammo": 2, "accessible": True}
        ]
        batches = [{"batch_id": 0, "shooters": ["synth-mbc-1"]}]
        mb_result = simulate_batch_schedule(
            shooter_records,
            batches,
            storage_occupied=0,
            config=config,
            allow_storage_reactivation=False,
        )
        self.assertIsInstance(mb_result, dict)
        self.assertTrue(mb_result.get("simulation_only", False))
        self.assertFalse(mb_result.get("live_actions_performed", True))
        self.assertFalse(mb_result.get("live_taps_enabled", True))
        self.assertFalse(mb_result.get("live_execution_allowed", True))
        self.assertFalse(mb_result.get("gameplay_actions_performed", True))
        self.assertFalse(mb_result.get("timing_calibrated_to_game", True))

        # New extension: multi-batch candidate planning on synthetic GameState
        cand_result = plan_multi_batch_candidates(
            state,
            max_candidates=50,
            config=config,
        )
        self.assertIsInstance(cand_result, dict)
        self.assertIn("status", cand_result)
        self.assertIn("candidate_count", cand_result)
        self.assertIn("completion", cand_result)
        self.assertFalse(cand_result.get("evidence_verified", True))
        self.assertFalse(cand_result.get("live_execution_allowed", True))
        self.assertFalse(cand_result.get("gameplay_actions_performed", True))
        self.assertFalse(cand_result.get("game_taps_enabled", True))
        # Source state integrity when reported
        if "source_state_unchanged" in cand_result:
            self.assertTrue(cand_result["source_state_unchanged"])

        # No mutation of source
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_multi_batch_candidates_fail_closed_on_malformed(self):
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(None)
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates("not-a-state")
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(
                _make_synthetic_state(), max_candidates="nope"
            )
        with self.assertRaises(ValueError):
            plan_multi_batch_candidates(
                _make_synthetic_state(), max_candidates=0
            )


if __name__ == "__main__":
    unittest.main()
