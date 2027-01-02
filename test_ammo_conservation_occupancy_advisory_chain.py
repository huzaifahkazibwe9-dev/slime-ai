#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining ammo_reconciliation.reconcile_simulated_ammo
to occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from ammo_reconciliation import reconcile_simulated_ammo, validate_ammo_observation
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board():
    """Minimal structural board for occupancy after ammo advisory."""
    return [
        ["cyan", None],
        [None, "white"],
    ]


class AmmoConservationOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.observations = {
            "capture_session_id": "synth-session-1",
            "board_snapshot_id": "sha256:" + "a" * 64,
            "observed_at": "2026-12-16T12:00:00+00:00",
            "position_id": "pos-1",
            "ammo_verified_by_user": False,  # deliberately not confirmed
        }

    def test_synthetic_ammo_conservation_occupancy_advisory_chain(self):
        """Chain reconcile_simulated_ammo (and optional observation validation)
        to build_occupancy_mask on pure in-memory synthetic data.

        Confirms conservation status is advisory only, occupancy provisional
        (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False,
        and fail-closed TypeError/ValueError on malformed inputs to validators.
        """
        # Valid conservation
        recon = reconcile_simulated_ammo(initial_ammo=5, shots_used=2, reported_remaining=3)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")
        self.assertEqual(recon["expected_remaining"], 3)
        # No gameplay claim
        self.assertIs(recon.get("gameplay_verified"), False)
        self.assertIs(recon.get("game_taps_enabled"), False)

        # Zero-ammo edge
        zero = reconcile_simulated_ammo(0, 0, 0)
        self.assertTrue(zero["consistent"])
        self.assertEqual(zero["expected_remaining"], 0)

        # Over-consumption is inconsistent (not fail-closed, but not consistent)
        over = reconcile_simulated_ammo(3, 5, 0)
        self.assertFalse(over["consistent"])
        self.assertEqual(over["status"], "AMMUNITION_DELTA_MISMATCH")
        self.assertEqual(over["expected_remaining"], 0)

        # Invalid counts return advisory invalid status (does not raise)
        invalid = reconcile_simulated_ammo(-1, 1, 0)
        self.assertFalse(invalid["consistent"])
        self.assertEqual(invalid["status"], "INVALID_AMMUNITION_COUNTS")
        self.assertIsNone(invalid["expected_remaining"])

        bad_type = reconcile_simulated_ammo("5", 1, 4)
        self.assertFalse(bad_type["consistent"])
        self.assertEqual(bad_type["status"], "INVALID_AMMUNITION_COUNTS")

        none_shots = reconcile_simulated_ammo(5, None, 4)
        self.assertFalse(none_shots["consistent"])
        self.assertEqual(none_shots["status"], "INVALID_AMMUNITION_COUNTS")

        # Observation validation remains advisory / not verified without human confirm
        obs = validate_ammo_observation("pos-1", 5, self.observations)
        self.assertFalse(obs["verified"])
        self.assertFalse(obs["checks"]["explicit_user_confirmation"])

        # Chain to occupancy
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)

        # Safety flag stays disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Fail-closed on malformed inputs to validators that raise
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation("", 5, self.observations)
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation("pos", 5, "not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Negative remaining reported when expected non-negative is mismatch
        mismatch = reconcile_simulated_ammo(5, 2, 4)
        self.assertFalse(mismatch["consistent"])
        self.assertEqual(mismatch["status"], "AMMUNITION_DELTA_MISMATCH")


if __name__ == "__main__":
    unittest.main()
