#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for firing_observation.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from firing_observation import validate_observation
from occupancy_mask import build_occupancy_mask
import main


class FiringObservationAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.occupancy_board = [
            ["red", "blue"],
            ["green", "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_valid_observation_advisory_chain(self):
        ok, msg = validate_observation(
            "bottom_1", "up", [10, 20], 40, 39, True
        )
        self.assertTrue(ok)
        self.assertIn("consistent", msg.lower())

        # Chain to occupancy_mask on independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 2)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises(TypeError):
            validate_observation(123, "up", [10, 20], 40, 39, True)
        with self.assertRaises(TypeError):
            validate_observation("", "up", [10, 20], 40, 39, True)
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", 123, [10, 20], 40, 39, True)
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", "up", [10, 20], 40, 39, "yes")
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", "up", "not a cell", 40, 39, True)
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", "up", [10, 20], True, 39, True)
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", "up", [10, 20], 40, True, True)


if __name__ == "__main__":
    unittest.main()
