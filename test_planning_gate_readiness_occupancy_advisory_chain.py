#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining planning_gate.evaluate_planning
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms planning evaluation remains advisory (gameplay_verified,
game_taps_enabled and actions_performed remain false; planning_evidence_verified
false on incomplete evidence; decision NO_VERIFIED_PLANNING_CANDIDATES),
readiness assessment stays diagnostic-only (game_taps_enabled and
autonomous_play_ready false, diagnostic_ready true), occupancy provisional
(verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed inputs.
"""

import copy
import unittest

from planning_gate import evaluate_planning
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_report():
    """Minimal valid planning report with incomplete evidence (no live eligibility)."""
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
        "results": [{
            "position_id": "left_2",
            "observed_ammo": 0,
            "identity_verified": False,
            "planning_eligible": False,
            "scenarios": [{
                "target_colour": "cyan",
                "status": "EXPOSED_MATCHING_RUN",
                "exposed_matching_count": 2,
                "confidence_eligible": False,
                "planning_eligible": False,
            }],
        }],
    }


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-planning-gate-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class PlanningGateReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.report = _make_synthetic_report()
        self.original_report = copy.deepcopy(self.report)
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_planning_gate_readiness_occupancy_advisory_chain(self):
        """Chain planning evaluation to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms planning remains advisory (no verified candidates, no gameplay
        or taps claimed), readiness diagnostic-only, occupancy provisional,
        inputs not mutated, and GAME_TAPS_ENABLED stays False.
        """
        # 1. Planning gate on incomplete synthetic report (advisory only)
        result = evaluate_planning(self.report)
        self.assertIsInstance(result, dict)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertFalse(result["planning_evidence_verified"])
        self.assertEqual(result["decision"], "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertIsInstance(result["counts"], dict)
        self.assertGreaterEqual(result["counts"]["scenarios_checked"], 1)
        self.assertEqual(self.report, self.original_report)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "planning_gate_advisory": True,
            "decision": result["decision"],
            "planning_evidence_verified": result["planning_evidence_verified"],
            "eligible_scenarios": result["counts"].get("eligible_scenarios", 0),
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_state_board)

        # 3. Occupancy mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            evaluate_planning(None)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_planning("not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_planning(self.report, candidate_report="bad")
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})  # bad state
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, None, {}, {}, {})  # bad audit
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
