#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for sequential_firing_simulator.simulate_sequence.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from sequential_firing_simulator import simulate_sequence
from occupancy_mask import build_occupancy_mask


def _make_synthetic_board():
    """Minimal rectangular board for offline advisory testing."""
    return [
        ["cyan", "cyan", None],
        [None, "white", None],
        [None, None, "cyan"],
    ]


def _make_synthetic_shooters():
    return [
        {
            "id": "s1",
            "direction": "top_down",
            "lane": 0,
            "colour": "cyan",
            "ammo": 2,
        },
        {
            "id": "s2",
            "direction": "left_right",
            "lane": 1,
            "colour": "white",
            "ammo": 1,
        },
    ]


class SequentialFiringSimulatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.shooters = _make_synthetic_shooters()
        self.original_shooters = copy.deepcopy(self.shooters)
        self.occupancy_board = copy.deepcopy(self.board)
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_sequential_firing_advisory_chain(self):
        """Extend synthetic offline pipeline with simulate_sequence
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (gameplay_actions_performed remains False,
        original_board_unchanged True), inputs not mutated, occupancy
        provisional, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        # Valid synthetic sequence produces advisory result
        result = simulate_sequence(self.board, self.shooters)
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertTrue(result.get("original_board_unchanged", False))
        self.assertIsInstance(result.get("shooters_simulated"), int)
        self.assertIsInstance(result.get("total_shots_used"), int)
        self.assertIsInstance(result.get("total_pixels_removed"), int)
        self.assertIsInstance(result.get("remaining_pixels"), int)
        self.assertIsInstance(result.get("results"), list)
        self.assertIsInstance(result.get("final_board"), list)

        # Source inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.shooters, self.original_shooters)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        # Occupancy is provisional; no verification claimed

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any simulation."""
        with self.assertRaises(TypeError):
            simulate_sequence("not-a-board", self.shooters)

        with self.assertRaises(TypeError):
            simulate_sequence(self.board, "not-a-list")

        with self.assertRaises(TypeError):
            simulate_sequence(None, self.shooters)

        with self.assertRaises(ValueError):
            # Empty board
            simulate_sequence([], self.shooters)

        with self.assertRaises(ValueError):
            # Non-rectangular
            simulate_sequence([["a"], ["b", "c"]], self.shooters)

        with self.assertRaises(TypeError):
            # Bad shooter type
            simulate_sequence(self.board, [{"direction": "top_down", "lane": True, "colour": "cyan", "ammo": 1}])

        with self.assertRaises(ValueError):
            # Negative ammo
            simulate_sequence(self.board, [{"direction": "top_down", "lane": 0, "colour": "cyan", "ammo": -1}])

        with self.assertRaises(ValueError):
            # Unsupported direction
            simulate_sequence(self.board, [{"direction": "diagonal", "lane": 0, "colour": "cyan", "ammo": 1}])


if __name__ == "__main__":
    unittest.main()
