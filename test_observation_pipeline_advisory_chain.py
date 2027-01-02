#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for observation_pipeline.evaluate_observations.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from observation_pipeline import evaluate_observations
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_observation(size=35, colour="cyan"):
    """Minimal valid observation dict with a rectangular colour board."""
    board = [[colour] * size for _ in range(size)]
    return {
        "image_size": [size * 10, size * 10],
        "grid_size": [size, size],
        "bounds": [0, 0, size * 10, size * 10],
        "board": board,
    }


class ObservationPipelineAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.previous = _make_synthetic_observation()
        self.current = _make_synthetic_observation()
        self.original_previous_board = copy.deepcopy(self.previous["board"])
        self.original_current_board = copy.deepcopy(self.current["board"])

    def test_synthetic_evaluate_observations_advisory_chain(self):
        """Extend synthetic offline pipeline with observation_pipeline.evaluate_observations
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (game_taps_enabled false, transition_verified false),
        inputs not mutated, occupancy provisional (verified=False),
        and fail-closed TypeError on invalid inputs. No private fixtures.
        Offline/advisory only.
        """
        report = evaluate_observations(self.previous, self.current)
        self.assertIsInstance(report, dict)
        self.assertIn(report["status"], ("NO_BOARD_CHANGE", "EDGE_CHANGE_NEEDS_REVIEW", "INTERIOR_CHANGE_NEEDS_REVIEW"))
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["transition_verified"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertEqual(report["errors"], [])
        self.assertIsInstance(report["changed_cells"], int)

        # Inputs are never mutated
        self.assertEqual(self.previous["board"], self.original_previous_board)
        self.assertEqual(self.current["board"], self.original_current_board)

        # Chain one board to occupancy_mask
        occupancy = build_occupancy_mask(self.current["board"])
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            evaluate_observations("not-a-dict", self.current)
        with self.assertRaises(TypeError):
            evaluate_observations(self.previous, None)
        with self.assertRaises(TypeError):
            evaluate_observations(123, self.current)
        with self.assertRaises(TypeError):
            evaluate_observations(self.previous, [])

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("gameplay_verified", False))
        self.assertFalse(report.get("live_execution_allowed", False))


if __name__ == "__main__":
    unittest.main()
