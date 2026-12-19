#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining observation_pipeline,
region_detector and occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from observation_pipeline import evaluate_observations
from region_detector import find_connected_regions
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_observation(size=8, colour="cyan"):
    """Minimal valid observation dict with a rectangular colour board."""
    board = [[colour] * size for _ in range(size)]
    # Add a small non-background region for the detector
    board[2][2] = "red"
    board[2][3] = "red"
    board[3][2] = "red"
    return {
        "image_size": [size * 10, size * 10],
        "grid_size": [size, size],
        "bounds": [0, 0, size * 10, size * 10],
        "board": board,
    }


class ObservationRegionOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.previous = _make_synthetic_observation()
        self.current = _make_synthetic_observation()
        self.original_previous = copy.deepcopy(self.previous)
        self.original_current = copy.deepcopy(self.current)

    def test_synthetic_observation_region_occupancy_advisory_chain(self):
        """Chain evaluate_observations to find_connected_regions to build_occupancy_mask
        on pure in-memory synthetic data.

        Confirms advisory/structural outputs only (transition_verified, game_taps_enabled,
        gameplay flags remain false), inputs not mutated, occupancy provisional (verified=False),
        GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs.
        """
        # 1. Observation transition (advisory)
        report = evaluate_observations(self.previous, self.current)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("transition_verified", True))
        self.assertFalse(report.get("tile_removals_verified", True))
        # No gameplay_verified key is expected; do not claim it
        self.assertEqual(self.previous, self.original_previous)
        self.assertEqual(self.current, self.original_current)

        # 2. Region detection (structural)
        regions = find_connected_regions(self.current["board"])
        self.assertIsInstance(regions, list)
        self.assertGreater(len(regions), 0)
        for region in regions:
            self.assertIn("colour", region)
            self.assertIn("size", region)
            self.assertGreater(region["size"], 0)
            # Structural only; no verification claims
        # Input not mutated
        self.assertEqual(self.current["board"], self.original_current["board"])

        # 3. Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.current["board"])
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 8)
        self.assertEqual(occupancy["height"], 8)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            evaluate_observations("not-a-dict", self.current)
        with self.assertRaises(TypeError):
            evaluate_observations(self.previous, None)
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
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("live_execution_allowed", False))


if __name__ == "__main__":
    unittest.main()
