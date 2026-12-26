#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for persistent_transition.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from persistent_transition import persistent_transition
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_obs(board_rgb=None):
    """Minimal observation dict for offline advisory testing."""
    if board_rgb is None:
        board_rgb = [[[255, 255, 255] for _ in range(3)] for _ in range(3)]
    return {
        "image_size": [100, 100],
        "grid_size": [3, 3],
        "bounds": [0, 0, 100, 100],
        "raw_rgb": board_rgb,
    }


class PersistentTransitionAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.obs_a = _make_synthetic_obs()
        self.obs_b = copy.deepcopy(self.obs_a)
        self.obs_c = copy.deepcopy(self.obs_a)
        # Introduce a persistent interior change for the happy path
        self.obs_b["raw_rgb"][1][1] = [100, 100, 100]
        self.obs_c["raw_rgb"][1][1] = [101, 100, 100]
        self.original_a = copy.deepcopy(self.obs_a)
        self.original_b = copy.deepcopy(self.obs_b)
        self.original_c = copy.deepcopy(self.obs_c)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_persistent_transition_advisory_chain(self):
        """Extend synthetic offline pipeline with persistent_transition
        chained to occupancy_mask on pure in-memory synthetic observations.
        Confirms advisory result (tile_removals_verified/board_transition_verified/
        game_taps_enabled remain False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        result = persistent_transition(self.obs_a, self.obs_b, self.obs_c)
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertIn("persistent_changes", result)
        self.assertGreaterEqual(result["persistent_changes"], 0)
        self.assertFalse(result.get("tile_removals_verified", True))
        self.assertFalse(result.get("board_transition_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertTrue(result.get("persistent_changes_are_candidates_only", False))

        # Source inputs not mutated
        self.assertEqual(self.obs_a, self.original_a)
        self.assertEqual(self.obs_b, self.original_b)
        self.assertEqual(self.obs_c, self.original_c)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        # Occupancy is provisional; no verification claimed

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any evaluation."""
        valid = _make_synthetic_obs()

        with self.assertRaises(TypeError):
            persistent_transition("not-a-dict", valid, valid)

        with self.assertRaises(TypeError):
            persistent_transition(valid, None, valid)

        with self.assertRaises(TypeError):
            persistent_transition(valid, valid, 42)

        with self.assertRaises(ValueError):
            bad = copy.deepcopy(valid)
            bad["grid_size"] = [True, 3]
            persistent_transition(bad, valid, valid)

        with self.assertRaises(ValueError):
            bad = copy.deepcopy(valid)
            bad["raw_rgb"] = []
            persistent_transition(bad, valid, valid)

        with self.assertRaises(ValueError):
            persistent_transition(valid, valid, valid, threshold=float("nan"))

        with self.assertRaises(ValueError):
            persistent_transition(valid, valid, valid, stability=-1)

        with self.assertRaises(ValueError):
            bad_rgb = copy.deepcopy(valid)
            bad_rgb["raw_rgb"][0][0] = [True, 0, 0]
            persistent_transition(valid, bad_rgb, valid)


if __name__ == "__main__":
    unittest.main()
