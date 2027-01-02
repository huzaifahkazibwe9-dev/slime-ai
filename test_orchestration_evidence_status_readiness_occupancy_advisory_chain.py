#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining orchestration.evidence_status
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms evidence status remains advisory (evidence_gate_passed, game_taps_enabled
and actions_performed remain false on incomplete synthetic evidence), readiness
assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs. Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from orchestration import evidence_status
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_evidence():
    """Minimal valid-looking incomplete evidence dicts for offline advisory testing."""
    base = {
        "board_snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "synthetic-session-1",
        "captured_at": "2026-12-16T10:00:00+00:00",
        "timestamp_identified": True,
    }
    planning = {**base, "conveyor_timing_calibrated": False, "capture_freshness_verified": False}
    identity = {**base, "snapshot_linked": True, "capture_session_linked": True}
    snapshot = {**base, "synchronised": False, "planning_allowed_by_sync": False}
    candidates = {**base, "identity_verified": False, "candidate_provenance_verified": False}
    return planning, identity, snapshot, candidates


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 board with a few distinct colour regions and empties."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-orch-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class OrchestrationEvidenceStatusReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.planning, self.identity, self.snapshot, self.candidates = _make_synthetic_evidence()
        self.original_planning = copy.deepcopy(self.planning)
        self.original_identity = copy.deepcopy(self.identity)
        self.original_snapshot = copy.deepcopy(self.snapshot)
        self.original_candidates = copy.deepcopy(self.candidates)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain evidence_status -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure evidence status on incomplete synthetic evidence
        result = evidence_status(self.planning, self.identity, self.snapshot, self.candidates)
        self.assertIsInstance(result, dict)
        self.assertIn("checks", result)
        self.assertIn("evidence_gate_passed", result)
        self.assertFalse(result.get("evidence_gate_passed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("actions_performed", True))

        # Source inputs not mutated by evidence status
        self.assertEqual(self.planning, self.original_planning)
        self.assertEqual(self.identity, self.original_identity)
        self.assertEqual(self.snapshot, self.original_snapshot)
        self.assertEqual(self.candidates, self.original_candidates)

        # 2. Chain to readiness assessment with incomplete evidence
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
        }
        audit_dict = {}  # incomplete evidence
        calibration_dict = {}
        identity_dict = {}
        readiness = assess(self.state, audit_dict, calibration_dict, identity_dict, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))  # provisional
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Inputs not mutated after full chain
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.planning, self.original_planning)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            evidence_status(123, self.identity, self.snapshot, self.candidates)  # not dict or None
        with self.assertRaises((TypeError, ValueError)):
            evidence_status(self.planning, "bad", self.snapshot, self.candidates)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
