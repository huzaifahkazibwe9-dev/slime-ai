#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for color_components.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from color_components import find_components
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board():
    return [
        ["red", "red", "blue"],
        ["red", "blue", "blue"],
        ["green", "green", "red"],
    ]


class ColorComponentsAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_color_components_advisory_chain(self):
        """Extend synthetic offline pipeline with find_components
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (gameplay_verified remains False,
        no gameplay verification claimed), inputs not mutated,
        occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        result = find_components(self.board)
        self.assertIsInstance(result, dict)
        self.assertIn("red", result)
        self.assertIn("blue", result)
        self.assertIn("green", result)
        # Components are sorted by size descending
        self.assertGreaterEqual(result["red"][0]["size"], result["red"][-1]["size"])
        # No gameplay verification is claimed
        self.assertFalse(result.get("gameplay_verified", False))

        # Source inputs not mutated
        self.assertEqual(self.board, self.original_board)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any evaluation."""
        with self.assertRaises(TypeError):
            find_components("not-a-list")

        with self.assertRaises(TypeError):
            find_components([["red"], "not-a-list"])

        with self.assertRaises(ValueError):
            find_components([["red", "blue"], ["red"]])  # non-rectangular

        with self.assertRaises(TypeError):
            find_components([["red", 123]])  # non-string cell

        with self.assertRaises(ValueError):
            find_components([["red", "   "]])  # empty/whitespace label


if __name__ == "__main__":
    unittest.main()
