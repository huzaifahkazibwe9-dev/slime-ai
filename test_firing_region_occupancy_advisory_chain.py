#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression: firing_simulator.simulate
chained to region_detector.find_connected_regions and occupancy_mask.

Pure in-memory synthetic data only. Confirms advisory results only
(no gameplay flags claimed), inputs not mutated, occupancy provisional,
and fail-closed TypeError/ValueError on malformed inputs.
No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from firing_simulator import simulate, validate_board
from region_detector import find_connected_regions
from occupancy_mask import build_occupancy_mask


def _make_synthetic_board(size=35):
    """Minimal 35x35 board with a small non-background region for region detection."""
    board = [["cyan"] * size for _ in range(size)]
    # Place a small red region that a top_down shot on lane 10 can partially clear
    for r in range(2, 5):
        for c in range(9, 12):
            board[r][c] = "red"
    return board


class FiringRegionOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original = copy.deepcopy(self.board)

    def test_synthetic_firing_to_region_to_occupancy_advisory_chain(self):
        """Chain simulate -> find_connected_regions -> build_occupancy_mask.

        Confirms:
        - simulate works on private copy; original board unchanged
        - regions are structural (no verification flags)
        - occupancy remains provisional (verified=False)
        - GAME_TAPS_ENABLED / gameplay flags stay false
        - fail-closed on invalid inputs
        """
        # Valid synthetic shot
        result = simulate(self.board, "top_down", 10, "red", 5)
        self.assertIsInstance(result, dict)
        self.assertIn("simulated_board", result)
        self.assertIsNot(result["simulated_board"], self.board)
        # Original input board never mutated
        self.assertEqual(self.board, self.original)
        # Simulated board is a private copy
        simulated = result["simulated_board"]
        self.assertIsInstance(simulated, list)
        self.assertEqual(len(simulated), 35)

        # Chain to region detector on the (private) simulated board
        regions = find_connected_regions(simulated, background="cyan")
        self.assertIsInstance(regions, list)
        # Structural only; no verification claimed by region detector
        for region in regions:
            self.assertIsInstance(region, dict)
            self.assertIn("colour", region)
            self.assertIn("size", region)
            self.assertFalse(region.get("verified", False))
            self.assertFalse(region.get("gameplay_verified", False))
            self.assertFalse(region.get("game_taps_enabled", False))

        # Chain occupancy on original synthetic board (provisional)
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 35)
        self.assertEqual(occupancy.get("width"), 35)
        # Inputs still unchanged
        self.assertEqual(self.board, self.original)

    def test_fail_closed_on_invalid_inputs(self):
        # firing_simulator rejects bad boards / args
        with self.assertRaises((TypeError, ValueError)):
            simulate("not-a-board", "top_down", 10, "red", 5)
        with self.assertRaises((TypeError, ValueError)):
            simulate(self.board, "invalid_dir", 10, "red", 5)
        with self.assertRaises((TypeError, ValueError)):
            simulate(self.board, "top_down", -1, "red", 5)
        with self.assertRaises((TypeError, ValueError)):
            simulate(self.board, "top_down", 10, "", 5)
        with self.assertRaises((TypeError, ValueError)):
            simulate(self.board, "top_down", 10, "red", -1)

        # region_detector rejects bad boards
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([])
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([["red"], "not-a-row"])
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([["red", "blue"], ["red"]])  # non-rectangular

        # occupancy rejects bad boards
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
