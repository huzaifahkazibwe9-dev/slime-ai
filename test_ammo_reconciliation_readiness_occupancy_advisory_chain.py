#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining ammo_reconciliation.validate_ammo_observation
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic observation dicts and boards. Does not enable gameplay taps,
does not invent human labels, and does not depend on private Level 39 fixtures. Confirms
ammo observation validation remains advisory (verified only with explicit user confirmation;
incomplete synthetic observations fail closed on verified=False), readiness assessment stays
diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on
valid 35x35 state), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from ammo_reconciliation import validate_ammo_observation, reconcile_simulated_ammo
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board with a few distinct regions and empties."""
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
    shooter = Shooter(id="synth-ammo-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_incomplete_observations():
    """Synthetic incomplete observations that must not be verified (no invented confirmation)."""
    return {
        "position_id": "bottom_1",
        "capture_session_id": "synthetic-offline-not-a-game-capture",
        "board_snapshot_id": "sha256:" + "b" * 64,
        "observed_at": "2026-12-18T12:00:00+00:00",
        "ammo_verified_by_user": False,  # deliberately not True
    }


class AmmoReconciliationReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observations = _make_incomplete_observations()
        self.original_observations = copy.deepcopy(self.observations)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain validate_ammo_observation -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure ammo observation validation (incomplete -> verified=False)
        evidence = validate_ammo_observation("bottom_1", 12, self.observations)
        self.assertIsInstance(evidence, dict)
        self.assertFalse(evidence.get("verified", True))
        self.assertFalse(evidence["checks"].get("explicit_user_confirmation", True))
        self.assertTrue(evidence["checks"].get("ammo_is_non_negative_integer", False))
        self.assertEqual(evidence.get("ammo"), 12)
        self.assertEqual(evidence.get("source"), "conveyor_visual_observation")

        # Reconciliation remains advisory
        recon = reconcile_simulated_ammo(20, 7, 13)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")

        # Inputs not mutated
        self.assertEqual(self.observations, self.original_observations)

        # 2. Derive incomplete advisory dict and chain to readiness
        audit_dict = {
            "annotation_validated": False,
            "annotation_error_count": 1,
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "annotation_validated": False,
        }
        readiness = assess(self.state, audit_dict, calibration_dict, identity_dict, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # State not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertFalse(self.state.colour_mappings_verified)

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 35)
        self.assertIn("mask", occupancy)
        self.assertIn("foreground_counts", occupancy)

        # Board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation(None, 12, self.observations)
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation("bottom_1", 12, None)
        with self.assertRaises((TypeError, ValueError)):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Still no taps
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
