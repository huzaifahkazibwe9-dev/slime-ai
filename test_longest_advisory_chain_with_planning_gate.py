#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → multi_batch_candidate_planner.plan_multi_batch_candidates → planning_gate.evaluate_planning.

Extends the longest pure in-memory advisory chain with planning-gate evaluation
on a synthetic incomplete reachability/confidence report.
Confirms structural results only (planning_evidence_verified/gameplay_verified/
game_taps_enabled/actions_performed remain False under incomplete evidence),
source state unchanged, all verification flags remain false, no mutation of
inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from readiness_coordinator import assess as assess_readiness
from multi_batch_planner import simulate_batch_schedule
from multi_batch_candidate_planner import plan_multi_batch_candidates
from planning_gate import evaluate_planning
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


def _make_synthetic_state():
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-pg-1",
        color="red",
        ammo=2,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
        group_id="synth-g-pg",
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


def _make_synthetic_planning_report():
    """Minimal incomplete planning report (no verified evidence)."""
    return {
        "level": 39,
        "board_dimensions": [2, 2],
        "same_board_state_confirmed": False,
        "capture_freshness": {"fresh": False},
        "board_snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "synthetic-offline-not-a-game-capture",
        "captured_at": "2026-11-23T10:00:00+00:00",
        "timestamp_identified": True,
        "conveyor_identity_verified": False,
        "gameplay_verified": False,
        "confidence_audit": {
            "game_taps_enabled": False,
            "source_snapshot_id": "sha256:" + "a" * 64,
            "snapshot_match_verified": True,
        },
        "results": [
            {
                "position_id": "left_2",
                "observed_ammo": 0,
                "identity_verified": False,
                "planning_eligible": False,
                "scenarios": [
                    {
                        "target_colour": "cyan",
                        "status": "EXPOSED_MATCHING_RUN",
                        "exposed_matching_count": 1,
                        "confidence_eligible": False,
                    }
                ],
            }
        ],
    }


class LongestAdvisoryChainPlanningGateTests(unittest.TestCase):
    def test_planning_gate_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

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

        shooter_records = [
            {"id": "synth-pg-1", "color": "red", "ammo": 2, "accessible": True}
        ]
        batches = [{"batch_id": 0, "shooters": ["synth-pg-1"]}]
        mb_result = simulate_batch_schedule(
            shooter_records,
            batches,
            storage_occupied=0,
            config=config,
            allow_storage_reactivation=False,
        )
        self.assertIsInstance(mb_result, dict)
        self.assertTrue(mb_result.get("simulation_only", False))
        self.assertFalse(mb_result.get("live_execution_allowed", True))
        self.assertFalse(mb_result.get("live_actions_performed", True))
        self.assertFalse(mb_result.get("gameplay_actions_performed", True))
        if "game_taps_enabled" in mb_result:
            self.assertFalse(mb_result["game_taps_enabled"])

        cand_result = plan_multi_batch_candidates(
            state,
            max_candidates=50,
            config=config,
        )
        self.assertIsInstance(cand_result, dict)
        self.assertFalse(cand_result.get("evidence_verified", True))
        self.assertFalse(cand_result.get("live_execution_allowed", True))
        self.assertFalse(cand_result.get("game_taps_enabled", True))

        # New extension: planning gate on synthetic incomplete report
        report = _make_synthetic_planning_report()
        original_report = copy.deepcopy(report)
        gate_result = evaluate_planning(report)
        self.assertIsInstance(gate_result, dict)
        self.assertIn("decision", gate_result)
        self.assertIn("counts", gate_result)
        self.assertFalse(gate_result.get("planning_evidence_verified", True))
        self.assertFalse(gate_result.get("gameplay_verified", True))
        self.assertFalse(gate_result.get("game_taps_enabled", True))
        self.assertFalse(gate_result.get("actions_performed", True))
        # Input report not mutated
        self.assertEqual(report, original_report)

        # Source GameState unchanged
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_planning_gate_fail_closed_on_malformed(self):
        with self.assertRaises(TypeError):
            evaluate_planning(None)
        with self.assertRaises(TypeError):
            evaluate_planning("not-a-dict")
        with self.assertRaises(TypeError):
            evaluate_planning(
                _make_synthetic_planning_report(),
                candidate_report="bad",
            )


if __name__ == "__main__":
    unittest.main()
