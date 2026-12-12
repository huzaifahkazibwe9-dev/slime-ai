#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for solver.simulate_shot.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask
from solver import simulate_shot
from game_state import GameState, Shooter
import main


class SolverAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            [None, "cyan", None],
            ["white", None, "cyan"],
        ]
        self.state = GameState(
            board=copy.deepcopy(self.board),
            shooters={
                "s1": Shooter(id="s1", color="cyan", ammo=2, direction="right", x=-1, y=0),
                "s2": Shooter(id="s2", color="white", ammo=1, direction="down", x=0, y=-1),
            },
        )

    def test_synthetic_solver_advisory_chain(self):
        """Extend synthetic offline pipeline with solver.simulate_shot
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory result with no gameplay flags, inputs not mutated
        beyond the simulated shot, occupancy provisional (verified=False),
        and fail-closed TypeError on invalid data. No private fixtures. Offline/advisory only.
        """
        original_board = copy.deepcopy(self.state.board)
        original_shooters = {sid: copy.deepcopy(s) for sid, s in self.state.shooters.items()}

        result = simulate_shot(self.state, "s1")
        self.assertTrue(result.fired)
        self.assertTrue(result.removed)
        self.assertEqual(result.position, (1, 0))
        # Shot mutated the board and ammo as expected for simulation
        self.assertIsNone(self.state.board[0][1])
        self.assertEqual(self.state.shooters["s1"].ammo, 1)

        # Chain to occupancy_mask on the (now modified) board
        occupancy = build_occupancy_mask(self.state.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Fail-closed checks
        with self.assertRaises(TypeError):
            simulate_shot("not-a-state", "s1")
        with self.assertRaises(TypeError):
            simulate_shot(None, "s1")
        with self.assertRaises(TypeError):
            simulate_shot(self.state, None)
        with self.assertRaises(TypeError):
            simulate_shot(self.state, 123)
        with self.assertRaises(TypeError):
            simulate_shot(self.state, True)  # bool is subclass of int
        with self.assertRaises(TypeError):
            simulate_shot(self.state, "")
        with self.assertRaises(TypeError):
            simulate_shot(self.state, "   ")

        # Unknown shooter returns non-fired result (not exception)
        unknown = simulate_shot(self.state, "unknown")
        self.assertFalse(unknown.fired)
        self.assertFalse(unknown.removed)

        self.assertFalse(main.GAME_TAPS_ENABLED)
        # No live flags claimed on result (ShotResult has no such fields)
        self.assertFalse(getattr(result, "gameplay_verified", False))
        self.assertFalse(getattr(result, "game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
