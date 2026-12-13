#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for GameState construction.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from occupancy_mask import build_occupancy_mask


def make_valid_board():
    """Minimal valid synthetic board."""
    return [
        ["red", None],
        [None, "blue"],
    ]


def make_valid_shooters():
    """Minimal valid synthetic shooters."""
    return {
        "S1": Shooter("S1", "red", 5, direction="up"),
    }


class GameStateAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = make_valid_board()
        self.original_board = copy.deepcopy(self.board)
        self.shooters = make_valid_shooters()
        self.original_shooters = copy.deepcopy(self.shooters)
        # Independent board for occupancy chain
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_game_state_advisory_chain(self):
        """Extend synthetic offline pipeline with GameState construction
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory behaviour (construction succeeds on valid data;
        no gameplay_verified or game_taps_enabled claimed), inputs not mutated,
        occupancy provisional, and fail-closed TypeError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        # Valid path: construction succeeds
        state = GameState(board=self.board, shooters=self.shooters)
        self.assertIsInstance(state, GameState)
        self.assertEqual(state.height, 2)
        self.assertEqual(state.width, 2)
        # Safety: no verification flags claimed by GameState
        self.assertFalse(getattr(state, "gameplay_verified", False))
        self.assertFalse(getattr(state, "game_taps_enabled", False))
        self.assertFalse(getattr(state, "actions_performed", False))

        # Inputs are never mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.shooters, self.original_shooters)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed cases
        with self.assertRaises(TypeError):
            GameState(board="not a list")
        with self.assertRaises(TypeError):
            GameState(board=None)
        with self.assertRaises(TypeError):
            GameState(board=self.board, shooters="not a dict")
        with self.assertRaises(TypeError):
            GameState(board=self.board, shooters={"S1": "not a Shooter"})
        with self.assertRaises(TypeError):
            GameState(board=self.board, conveyor="not a list")
        with self.assertRaises(TypeError):
            GameState(board=self.board, storage=None)
        with self.assertRaises(TypeError):
            GameState(board=[["red"], "not a list"])


if __name__ == "__main__":
    unittest.main()
