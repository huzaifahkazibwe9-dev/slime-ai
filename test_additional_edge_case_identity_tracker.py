#!/usr/bin/env python3
"""Additional edge-case regressions for identity_tracker.validate_observations.

Covers non-list observations (TypeError), non-dict items (TypeError),
bool/non-True verified flags rejected, non-string IDs treated as unknown,
empty observations list accepted, and confirms pure advisory behaviour:
inputs not mutated, GAME_TAPS_ENABLED remains False.
Offline/advisory only. No private fixtures or live data.
"""

import copy
import unittest

import main
from identity_tracker import validate_observations


class AdditionalIdentityTrackerEdgeCases(unittest.TestCase):
    def setUp(self):
        self.shooters = {"s1": {"id": "s1"}, "s2": {"id": "s2"}}
        self.positions = {"p1": {"id": "p1"}, "p2": {"id": "p2"}}
        self.valid_obs = [
            {
                "frame_id": "frame-1",
                "position_id": "p1",
                "shooter_id": "s1",
                "verified": True,
            }
        ]

    def test_non_list_observations_raises_type_error(self):
        for bad in (None, 42, {}, "str", ({})):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    validate_observations(bad, self.shooters, self.positions)

    def test_non_dict_observation_raises_type_error(self):
        with self.assertRaises(TypeError):
            validate_observations([42, self.valid_obs[0]], self.shooters, self.positions)

    def test_bool_verified_false_is_rejected(self):
        obs = copy.deepcopy(self.valid_obs)
        obs[0]["verified"] = False
        errors = validate_observations(obs, self.shooters, self.positions)
        self.assertTrue(any("unverified identity" in e for e in errors))

    def test_non_true_verified_rejected(self):
        for bad_verified in (None, 1, "true", [], {}):
            with self.subTest(verified=type(bad_verified).__name__):
                obs = copy.deepcopy(self.valid_obs)
                obs[0]["verified"] = bad_verified
                errors = validate_observations(obs, self.shooters, self.positions)
                self.assertTrue(any("unverified identity" in e for e in errors))

    def test_non_string_position_id_treated_as_unknown(self):
        obs = copy.deepcopy(self.valid_obs)
        obs[0]["position_id"] = 123
        errors = validate_observations(obs, self.shooters, self.positions)
        self.assertTrue(any("unknown position" in e for e in errors))

    def test_non_string_shooter_id_treated_as_unknown(self):
        obs = copy.deepcopy(self.valid_obs)
        obs[0]["shooter_id"] = True
        errors = validate_observations(obs, self.shooters, self.positions)
        self.assertTrue(any("unknown shooter" in e for e in errors))

    def test_empty_observations_list_accepted(self):
        errors = validate_observations([], self.shooters, self.positions)
        self.assertEqual(errors, [])

    def test_valid_synthetic_no_mutation_no_taps(self):
        obs = copy.deepcopy(self.valid_obs)
        original_obs = copy.deepcopy(obs)
        original_shooters = copy.deepcopy(self.shooters)
        original_positions = copy.deepcopy(self.positions)
        errors = validate_observations(obs, self.shooters, self.positions)
        self.assertEqual(errors, [])
        # Inputs not mutated
        self.assertEqual(obs, original_obs)
        self.assertEqual(self.shooters, original_shooters)
        self.assertEqual(self.positions, original_positions)
        # Global safety remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
