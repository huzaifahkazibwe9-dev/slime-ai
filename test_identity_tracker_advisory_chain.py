#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for identity_tracker.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from identity_tracker import validate_observations
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=4, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]


class IdentityTrackerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.shooters = {
            "s1": {"id": "s1", "color": "cyan"},
            "s2": {"id": "s2", "color": "red"},
        }
        self.positions = {
            "p1": {"id": "p1"},
            "p2": {"id": "p2"},
        }
        self.valid_observations = [
            {
                "frame_id": "synthetic-frame-1",
                "position_id": "p1",
                "shooter_id": "s1",
                "verified": True,
            }
        ]
        self.original_observations = copy.deepcopy(self.valid_observations)
        self.original_shooters = copy.deepcopy(self.shooters)
        self.original_positions = copy.deepcopy(self.positions)

    def test_synthetic_identity_tracker_advisory_chain(self):
        """Extend synthetic offline pipeline with identity_tracker.validate_observations
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory validation (errors empty only with explicit verified=True),
        inputs not mutated, occupancy provisional, and fail-closed TypeError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        # Valid observation with explicit verification
        errors = validate_observations(
            self.valid_observations, self.shooters, self.positions
        )
        self.assertEqual(errors, [])

        # Missing verification is advisory failure
        incomplete = copy.deepcopy(self.valid_observations)
        incomplete[0]["verified"] = False
        errors_bad = validate_observations(
            incomplete, self.shooters, self.positions
        )
        self.assertTrue(any("unverified identity" in e for e in errors_bad))

        # Unknown position is advisory failure
        unknown = copy.deepcopy(self.valid_observations)
        unknown[0]["position_id"] = "unknown_p"
        errors_unknown = validate_observations(
            unknown, self.shooters, self.positions
        )
        self.assertTrue(any("unknown position" in e for e in errors_unknown))

        # Inputs are never mutated
        self.assertEqual(self.valid_observations, self.original_observations)
        self.assertEqual(self.shooters, self.original_shooters)
        self.assertEqual(self.positions, self.original_positions)
        self.assertEqual(self.board, self.original_board)

        # Chain board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 4)
        self.assertEqual(occupancy["height"], 4)

        # Fail-closed checks
        with self.assertRaises((TypeError, ValueError)):
            validate_observations(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_observations(123)
        with self.assertRaises((TypeError, ValueError)):
            validate_observations("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            validate_observations(["not", "a", "dict"], shooters={}, positions={})
        with self.assertRaises((TypeError, ValueError)):
            validate_observations([], shooters="bad", positions={})
        with self.assertRaises((TypeError, ValueError)):
            validate_observations([], shooters={}, positions=42)

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(occupancy.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
