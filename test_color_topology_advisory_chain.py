#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for color_topology.analyze_board.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from color_topology import analyze_board
from occupancy_mask import build_occupancy_mask
import main


class ColorTopologyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", "blue"],
            ["red", "green", "blue"],
            ["green", "green", "blue"],
        ]
        self.original_board = copy.deepcopy(self.board)
        # Separate board for occupancy (independent)
        self.occupancy_board = [
            ["cyan", None, "cyan"],
            [None, "cyan", None],
            ["cyan", None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_color_topology_advisory_chain(self):
        """Extend synthetic offline pipeline with color_topology.analyze_board
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory topology report (gameplay_verified, pixel_removal_verified
        and game_taps_enabled remain False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        report = analyze_board(self.board)
        self.assertIsInstance(report, dict)
        self.assertIn("components", report)
        self.assertGreater(len(report["components"]), 0)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["pixel_removal_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["checks"]["all_cells_accounted_for"])
        self.assertTrue(report["checks"]["colour_counts_reconstructed"])

        # Inputs are never mutated
        self.assertEqual(self.board, self.original_board)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            analyze_board("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["a", "b"], ["c"]])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["a", None], ["b", "c"]])  # non-string cell
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["a", "   "], ["b", "c"]])  # whitespace-only
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["a", ""], ["b", "c"]])  # empty string

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(analyze_board, "game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
