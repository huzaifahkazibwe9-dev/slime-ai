#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for conveyor_identity_matcher
validators (validate_visual_observations, validate_visual_provenance,
validate_observation_provenance).

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from conveyor_identity_matcher import (
    validate_visual_observations,
    validate_visual_provenance,
    validate_observation_provenance,
)
from occupancy_mask import build_occupancy_mask


EXPECTED = [
    "bottom_1", "bottom_2", "right_1", "right_2",
    "top_1", "top_2", "left_1", "left_2",
]


def make_valid_observations():
    """Minimal valid synthetic observations."""
    return [
        {"position_id": position, "colour": "white", "ammo": 10}
        for position in EXPECTED
    ]


def make_valid_visual():
    """Minimal valid synthetic visual provenance."""
    return {
        "board_snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "session-001",
        "captured_at": "2026-11-23T10:00:00+03:00",
        "timestamp_identified": True,
    }


class ConveyorIdentityMatcherAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observations = make_valid_observations()
        self.original_observations = copy.deepcopy(self.observations)
        self.visual = make_valid_visual()
        self.original_visual = copy.deepcopy(self.visual)
        # Independent board for occupancy
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_conveyor_identity_matcher_advisory_chain(self):
        """Extend synthetic offline pipeline with conveyor_identity_matcher
        validators chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory behaviour (errors empty only on valid data;
        identity_verified and gameplay_taps_enabled remain unclaimed / False),
        inputs not mutated, occupancy provisional, and fail-closed
        TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        # Valid path: empty errors
        errors = validate_visual_observations(self.observations, EXPECTED)
        self.assertEqual(errors, [])

        provenance_errors = validate_visual_provenance(self.visual)
        self.assertEqual(provenance_errors, [])

        obs_errors = validate_observation_provenance(self.observations, self.visual)
        self.assertEqual(obs_errors, [])

        # Inputs are never mutated
        self.assertEqual(self.observations, self.original_observations)
        self.assertEqual(self.visual, self.original_visual)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_observations("not a list", EXPECTED)
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_observations(None, EXPECTED)
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_observations(self.observations, "not a collection")
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_provenance("not a dict")
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_provenance(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_observation_provenance("not a list", self.visual)
        with self.assertRaises((TypeError, ValueError)):
            validate_observation_provenance(None, self.visual)
        with self.assertRaises((TypeError, ValueError)):
            validate_observation_provenance(self.observations, "not a dict")
        with self.assertRaises((TypeError, ValueError)):
            validate_observation_provenance(self.observations, None)

        # Invalid content produces advisory errors (does not raise)
        bad_obs = make_valid_observations()
        bad_obs[0]["colour"] = "invalid_colour"
        self.assertTrue(len(validate_visual_observations(bad_obs, EXPECTED)) > 0)

        bad_visual = make_valid_visual()
        bad_visual["board_snapshot_id"] = "not-a-sha"
        self.assertTrue(len(validate_visual_provenance(bad_visual)) > 0)


if __name__ == "__main__":
    unittest.main()
