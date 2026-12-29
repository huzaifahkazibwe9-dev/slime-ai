#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for region_detector.

Uses only pure in-memory synthetic boards. Does not load private Level 39
fixtures, does not enable gameplay taps, and never claims verification.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask
from region_detector import find_connected_regions
import main


class RegionDetectorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", "cyan"],
            ["cyan", "blue", "blue"],
            ["green", "green", "red"],
        ]
        self.original = copy.deepcopy(self.board)

    def test_synthetic_region_detector_advisory_chain(self):
        """Extend synthetic offline pipeline with find_connected_regions
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory region list (no verified/gameplay flags claimed),
        fail-closed TypeError/ValueError on malformed boards, source board
        not mutated, occupancy provisional, GAME_TAPS_ENABLED remains False.
        No private fixtures. Offline/advisory only.
        """
        regions = find_connected_regions(self.board)
        self.assertIsInstance(regions, list)
        # Expected: red (2 cells), blue (2 cells), green (2 cells), red (1 cell)
        # Order is row-major discovery
        colours = [r["colour"] for r in regions]
        self.assertEqual(colours, ["red", "blue", "green", "red"])
        sizes = [r["size"] for r in regions]
        self.assertEqual(sizes, [2, 2, 2, 1])

        # No verification or gameplay flags on any region
        for r in regions:
            self.assertNotIn("verified", r)
            self.assertFalse(r.get("gameplay_verified"))
            self.assertFalse(r.get("game_taps_enabled"))
            self.assertFalse(r.get("live_execution_allowed"))

        # Source board not mutated
        self.assertEqual(self.board, self.original)

        # Fail-closed on malformed inputs
        with self.assertRaises(TypeError):
            find_connected_regions(None)
        with self.assertRaises(TypeError):
            find_connected_regions("not-a-board")
        with self.assertRaises(TypeError):
            find_connected_regions([])
        with self.assertRaises(ValueError):
            find_connected_regions([[]])
        with self.assertRaises(ValueError):
            find_connected_regions([["red"], ["red", "blue"]])  # non-rect
        with self.assertRaises(TypeError):
            find_connected_regions([["red", 42]])

        # Background-only board yields no regions
        empty_regions = find_connected_regions([["cyan", "cyan"], ["cyan", None]])
        self.assertEqual(empty_regions, [])

        # Advisory chain to occupancy_mask
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Global safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(occupancy.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
