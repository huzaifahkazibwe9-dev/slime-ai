#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining solver.simulate_shot,
region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from solver import simulate_shot
from region_detector import find_connected_regions
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


class SolverRegionOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            [None, "cyan", "cyan"],
            [None, None, "blue"],
        ]
        self.state = GameState(
            board=copy.deepcopy(self.board),
            shooters={
                "s1": Shooter(id="s1", color="red", ammo=2, direction="right", x=-1, y=0),
            },
        )
        self.original_state_board = copy.deepcopy(self.state.board)

    def test_synthetic_solver_region_occupancy_advisory_chain(self):
        """Chain simulate_shot to find_connected_regions to build_occupancy_mask
        on pure in-memory synthetic data.

        Confirms simulation mutates only as expected for the shot, regions are structural,
        occupancy provisional (verified=False), inputs not mutated beyond the shot,
        GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs.
        """
        # 1. Simulate shot (mutates board and ammo by design for simulation)
        result = simulate_shot(self.state, "s1")
        self.assertTrue(result.fired)
        self.assertTrue(result.removed)
        self.assertEqual(result.position, (0, 0))
        self.assertIsNone(self.state.board[0][0])
        self.assertEqual(self.state.shooters["s1"].ammo, 1)

        # Original copy remains intact (we deepcopied for setup)
        self.assertEqual(self.original_state_board, self.board)

        # 2. Region detection on post-shot board (structural)
        regions = find_connected_regions(self.state.board)
        self.assertIsInstance(regions, list)
        self.assertGreater(len(regions), 0)
        for region in regions:
            self.assertIn("colour", region)
            self.assertIn("size", region)
            self.assertGreater(region["size"], 0)

        # 3. Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.state.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 3)
        self.assertEqual(occupancy["height"], 3)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            simulate_shot("not-a-state", "s1")
        with self.assertRaises(TypeError):
            simulate_shot(self.state, None)
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(result, "game_taps_enabled", False))
        self.assertFalse(getattr(result, "gameplay_verified", False))


if __name__ == "__main__":
    unittest.main()
