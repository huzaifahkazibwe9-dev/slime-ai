#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for accessibility_utils.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from accessibility_utils import normalize_accessible_ids
from occupancy_mask import build_occupancy_mask
import main


class AccessibilityUtilsAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.occupancy_board = [["red", None], [None, "blue"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_accessibility_utils_advisory_chain(self):
        """Extend synthetic offline pipeline with normalize_accessible_ids
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory normalization (no gameplay flags claimed),
        inputs not mutated, occupancy provisional, and fail-closed TypeError
        on invalid observed shapes. No private fixtures. Offline/advisory only.
        """
        # Valid synthetic normalization produces a set of IDs
        observed = ["s1", "s2", 3]
        result = normalize_accessible_ids(observed)
        self.assertIsInstance(result, set)
        self.assertEqual(result, {"s1", "s2", "3"})

        # None yields empty set (no guessing)
        self.assertEqual(normalize_accessible_ids(None), set())

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)
        # Normalization itself claims no live flags
        self.assertFalse(getattr(result, "game_taps_enabled", False))

    def test_fail_closed_on_invalid_observed(self):
        """Confirm fail-closed TypeError on shapes that would silently mis-parse."""
        with self.assertRaises(TypeError):
            normalize_accessible_ids("not-an-iterable-of-ids")
        with self.assertRaises(TypeError):
            normalize_accessible_ids(b"bytes")
        with self.assertRaises(TypeError):
            normalize_accessible_ids({"id": "s1"})  # mapping rejected
        with self.assertRaises(TypeError):
            normalize_accessible_ids(42)
        with self.assertRaises(TypeError):
            normalize_accessible_ids(True)

        # Safety still holds after rejections
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
