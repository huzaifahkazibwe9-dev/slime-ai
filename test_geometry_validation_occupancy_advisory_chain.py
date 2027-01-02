#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining geometry_validation.validate_calibration
to occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from geometry_validation import validate_calibration
from occupancy_mask import build_occupancy_mask
import main


class GeometryValidationOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            [None, "cyan", "cyan"],
            [None, None, "blue"],
        ]
        self.original_board = copy.deepcopy(self.board)
        # Incomplete calibration that must fail closed (not user-confirmed).
        self.incomplete_calibration = {
            "verified_by_user": False,
            "image_size": [100, 100],
            "board_grid": [3, 3],
            "shooters": [],
            "directions": {},
        }

    def test_synthetic_geometry_validation_occupancy_advisory_chain(self):
        """Chain validate_calibration (fail-closed) to build_occupancy_mask on pure in-memory synthetic data.

        Confirms incomplete calibration raises ValueError, occupancy is provisional
        (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False,
        and fail-closed TypeError/ValueError on malformed inputs.
        """
        # 1. Geometry validation on incomplete data (must fail closed)
        with self.assertRaises(ValueError) as cm:
            validate_calibration(self.incomplete_calibration)
        self.assertIn("not user-confirmed", str(cm.exception).lower())

        # 2. Occupancy mask on synthetic board (provisional, structural)
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertEqual(occupancy["width"], 3)
        self.assertEqual(occupancy["height"], 3)
        self.assertGreater(occupancy["foreground_total"], 0)

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertFalse(self.incomplete_calibration["verified_by_user"])

        # Fail-closed checks
        with self.assertRaises(TypeError):
            validate_calibration(None)
        with self.assertRaises(TypeError):
            validate_calibration("not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))


if __name__ == "__main__":
    unittest.main()
