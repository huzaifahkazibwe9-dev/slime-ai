#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for ammo_reconciliation.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from ammo_reconciliation import (
    reconcile_simulated_ammo,
    validate_ammo_observation,
)
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=35, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour] * size for _ in range(size)]


class AmmoReconciliationAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.observations = {
            "position_id": "bottom_1",
            "capture_session_id": "synthetic-offline-not-a-game-capture",
            "board_snapshot_id": "synthetic-board-1",
            "observed_at": "2026-12-13T11:00:00+03:00",
            "ammo_verified_by_user": True,
        }
        self.original_observations = copy.deepcopy(self.observations)

    def test_synthetic_ammo_reconciliation_advisory_chain(self):
        """Extend synthetic offline pipeline with ammo_reconciliation
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory results (verified only with explicit confirmation,
        reconciliation status), inputs not mutated, occupancy provisional,
        and fail-closed TypeError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        # Valid observation with explicit confirmation
        evidence = validate_ammo_observation("bottom_1", 12, self.observations)
        self.assertTrue(evidence["verified"])
        self.assertTrue(evidence["checks"]["explicit_user_confirmation"])
        self.assertTrue(evidence["checks"]["ammo_is_non_negative_integer"])
        self.assertEqual(evidence["ammo"], 12)
        self.assertEqual(evidence["source"], "conveyor_visual_observation")

        # Reconciliation of simulated ammo
        recon = reconcile_simulated_ammo(20, 7, 13)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")
        self.assertEqual(recon["expected_remaining"], 13)

        # Mismatch case remains advisory (not verified gameplay)
        mismatch = reconcile_simulated_ammo(20, 7, 14)
        self.assertFalse(mismatch["consistent"])
        self.assertEqual(mismatch["status"], "AMMUNITION_DELTA_MISMATCH")

        # Inputs are never mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.observations, self.original_observations)

        # Chain board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            validate_ammo_observation(None, 12, self.observations)
        with self.assertRaises(TypeError):
            validate_ammo_observation("bottom_1", 12, None)
        with self.assertRaises(TypeError):
            validate_ammo_observation("bottom_1", 12, "not-a-dict")
        with self.assertRaises(TypeError):
            validate_ammo_observation("", 12, self.observations)

        # Invalid counts do not claim consistency
        invalid = reconcile_simulated_ammo(-1, 0, 0)
        self.assertFalse(invalid["consistent"])
        self.assertEqual(invalid["status"], "INVALID_AMMUNITION_COUNTS")

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(evidence.get("game_taps_enabled", False))
        self.assertFalse(recon.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
