#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining ammo_reconciliation
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms ammo observation/reconciliation remains advisory (verified only with
explicit confirmation flags, never upgrades to gameplay), readiness assessment
stays diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true), occupancy provisional (verified=False), inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.
"""

import copy
import unittest

from game_state import GameState, Shooter
from ammo_reconciliation import (
    validate_ammo_observation,
    reconcile_simulated_ammo,
)
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-ammo-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class AmmoReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.observations = {
            "position_id": "bottom_1",
            "capture_session_id": "synthetic-offline-not-a-game-capture",
            "board_snapshot_id": "synthetic-board-1",
            "observed_at": "2026-12-17T10:00:00+03:00",
            "ammo_verified_by_user": True,
        }
        self.original_observations = copy.deepcopy(self.observations)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_ammo_readiness_occupancy_advisory_chain(self):
        """Chain ammo validation/reconciliation to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms ammo results remain advisory (verified only via explicit
        flags, reconciliation status does not imply gameplay), readiness
        remains diagnostic-only (game_taps_enabled and autonomous_play_ready
        false, diagnostic_ready true), occupancy provisional (verified=False),
        inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
        TypeError/ValueError on malformed inputs.
        """
        # 1. Ammo observation validation (advisory; verified only with explicit confirmation)
        evidence = validate_ammo_observation("bottom_1", 12, self.observations)
        self.assertTrue(evidence["verified"])
        self.assertTrue(evidence["checks"]["explicit_user_confirmation"])
        self.assertEqual(evidence["ammo"], 12)
        self.assertEqual(self.observations, self.original_observations)

        # Reconciliation remains advisory (returns dict, never raises for bad counts)
        recon = reconcile_simulated_ammo(20, 7, 13)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "ammo_observation_advisory": True,
            "ammo_reconciled": recon["consistent"],
            "observed_ammo": evidence["ammo"],
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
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
            validate_ammo_observation(None, 12, self.observations)
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation("bottom_1", 12, None)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})  # bad state
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
