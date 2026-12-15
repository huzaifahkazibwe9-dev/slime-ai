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
        # Bools rejected for ammo (already covered above; kept for clarity)
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", "up", [10, 20], True, 39, True)

    def test_semantic_rejections_remain_advisory(self):
        """Unknown position, wrong direction/lane, no ammo decrease, out-of-board,
        unconfirmed observation, malformed cell length, and non-int coordinates
        all return (False, msg) without raising and without claiming verification.
        """
        cases = [
            ("unknown_pos", "up", [10, 20], 40, 39, True),  # unknown
            ("bottom_1", "down", [10, 20], 40, 39, True),   # wrong dir
            ("bottom_1", "up", [11, 20], 40, 39, True),     # wrong lane
            ("bottom_1", "up", [10, 20], 40, 40, True),     # no decrease
            ("bottom_1", "up", [10, 20], 40, 39, False),    # not directly observed
            ("top_1", "down", [27, 35], 40, 39, True),      # out of board
            ("bottom_1", "up", [10], 40, 39, True),         # short cell
            ("bottom_1", "up", [10, 20, 0], 40, 39, True),  # long cell
            ("bottom_1", "invalid", [10, 20], 40, 39, True), # bad direction string
            ("bottom_1", "up", [10, 20], 0, -1, True),      # non-positive before / negative after
            ("bottom_1", "up", [True, 20], 40, 39, True),   # bool coordinate -> False, not raise
            ("bottom_1", "up", [10, 1.5], 40, 39, True),    # float coordinate
        ]
        for args in cases:
            ok, msg = validate_observation(*args)
            self.assertFalse(ok)
            self.assertIsInstance(msg, str)
            self.assertGreater(len(msg), 0)
            # Never claims success or verification
            self.assertNotIn("consistent", msg.lower())

        # Still chain to occupancy after rejections; board untouched
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_whitespace_position_id_rejected(self):
        with self.assertRaises(TypeError):
            validate_observation("   ", "up", [10, 20], 40, 39, True)
        with self.assertRaises(TypeError):
            validate_observation("\t", "up", [10, 20], 40, 39, True)


if __name__ == "__main__":
    unittest.main()
