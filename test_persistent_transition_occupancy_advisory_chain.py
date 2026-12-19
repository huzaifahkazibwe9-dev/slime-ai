#!/usr/bin/env python3
"""Synthetic offline advisory chain: persistent transition to occupancy.

Chains persistent_transition.persistent_transition to occupancy_mask.build_occupancy_mask
on pure in-memory synthetic RGB observations and a derived board.
Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional
(verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.

No private fixtures. Offline/advisory only. No gameplay taps.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask
from persistent_transition import persistent_transition
import main


class PersistentTransitionOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        # Synthetic 2x2 RGB grids (baseline, first, second)
        self.baseline = {
            "image_size": [100, 100],
            "grid_size": [2, 2],
            "bounds": [0, 0, 100, 100],
            "raw_rgb": [
                [[255, 0, 0], [0, 255, 0]],
                [[0, 0, 255], [255, 255, 0]],
            ],
        }
        self.first = copy.deepcopy(self.baseline)
        self.first["raw_rgb"][0][0] = [200, 0, 0]  # change
        self.second = copy.deepcopy(self.baseline)
        self.second["raw_rgb"][0][0] = [190, 0, 0]  # stable change
        self.original_baseline = copy.deepcopy(self.baseline)
        self.original_first = copy.deepcopy(self.first)
        self.original_second = copy.deepcopy(self.second)

        # Derived board for occupancy (from colour labels, synthetic)
        self.board = [
            ["red", "green"],
            ["blue", "yellow"],
        ]
        self.original_board = copy.deepcopy(self.board)

    def test_persistent_to_occupancy_chain(self):
        """Chain persistent_transition to occupancy_mask.
        Confirms advisory outputs, no mutation of inputs, provisional occupancy,
        GAME_TAPS_ENABLED remains False.
        """
        report = persistent_transition(self.baseline, self.first, self.second, threshold=20, stability=30)
        self.assertIsInstance(report, dict)
        self.assertGreaterEqual(report.get("persistent_changes", 0), 0)
        self.assertFalse(report.get("tile_removals_verified", True))
        self.assertTrue(report.get("persistent_changes_are_candidates_only", False))
        self.assertIn("status", report)

        # Inputs not mutated
        self.assertEqual(self.baseline, self.original_baseline)
        self.assertEqual(self.first, self.original_first)
        self.assertEqual(self.second, self.original_second)

        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Board not mutated
        self.assertEqual(self.board, self.original_board)

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            persistent_transition(None, self.first, self.second)
        with self.assertRaises((TypeError, ValueError)):
            persistent_transition(self.baseline, "not-dict", self.second)
        with self.assertRaises((TypeError, ValueError)):
            persistent_transition(self.baseline, self.first, {"bad": True})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["red", 1]])  # invalid cell type

    def test_game_taps_remain_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
