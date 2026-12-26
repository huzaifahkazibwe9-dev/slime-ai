#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression: sequential_firing_simulator.simulate_sequence
chained to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask.

Pure in-memory synthetic data only. Confirms advisory results only
(no gameplay flags claimed), inputs not mutated, occupancy provisional,
regions structural, and fail-closed TypeError/ValueError on malformed inputs.
No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from sequential_firing_simulator import simulate_sequence
from region_detector import find_connected_regions
from occupancy_mask import build_occupancy_mask


def _make_synthetic_board():
    """Minimal rectangular board with a small region for detection."""
    board = [["cyan"] * 5 for _ in range(5)]
    # Small red region that sequential shots can affect
    for r in range(1, 3):
        for c in range(1, 3):
            board[r][c] = "red"
    return board


def _make_synthetic_shooters():
    return [
        {
            "id": "s1",
            "direction": "top_down",
            "lane": 1,
            "colour": "red",
            "ammo": 2,
        },
    ]


class SequentialFiringRegionOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original = copy.deepcopy(self.board)
        self.shooters = _make_synthetic_shooters()

    def test_synthetic_sequential_to_region_to_occupancy_advisory_chain(self):
        """Chain simulate_sequence -> find_connected_regions -> build_occupancy_mask.

        Confirms:
        - simulate_sequence uses private copy; original board unchanged
        - final_board is structural
        - regions are structural (no verification flags)
        - occupancy remains provisional (verified=False)
        - GAME_TAPS_ENABLED / gameplay flags stay false
        """
        result = simulate_sequence(self.board, self.shooters)
        self.assertIsInstance(result, dict)
        self.assertIn("final_board", result)
        self.assertIn("original_board_unchanged", result)
        self.assertTrue(result["original_board_unchanged"])
        self.assertFalse(result.get("gameplay_actions_performed", True))
        # Original input board never mutated
        self.assertEqual(self.board, self.original)
        final_board = result["final_board"]
        self.assertIsInstance(final_board, list)
        self.assertIsNot(final_board, self.board)

        # Chain to region detector on the final board
        regions = find_connected_regions(final_board, background="cyan")
        self.assertIsInstance(regions, list)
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
        # Inputs still unchanged
        self.assertEqual(self.board, self.original)

    def test_fail_closed_on_invalid_inputs(self):
        # sequential_firing_simulator rejects bad boards / shooters
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(None, self.shooters)
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(self.board, "not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(self.board, [{"id": "bad"}])  # missing required fields
        # region detector and occupancy fail closed on bad input
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")


if __name__ == "__main__":
    unittest.main()
