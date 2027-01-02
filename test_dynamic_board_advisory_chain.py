#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for dynamic_board_simulator.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from dynamic_board_simulator import simulate_dynamic_board
from game_state import GameState, Shooter
from occupancy_mask import build_occupancy_mask
import main


class DynamicBoardAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.minimal_state = GameState(
            board=[["red", None], [None, "blue"]],
            shooters={
                "s1": Shooter(
                    id="s1",
                    color="red",
                    ammo=3,
                    direction="up",
                    x=0,
                    y=1,
                    revealed=True,
                )
            },
        )

    def test_synthetic_dynamic_board_simulator_advisory_chain(self):
        """Extend synthetic offline pipeline with dynamic_board_simulator.simulate_dynamic_board
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report with gameplay_verified/live_execution_allowed/
        gameplay_actions_performed/game_taps_enabled remaining false,
        source_state_unchanged True, inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        state = self.minimal_state
        state_copy = copy.deepcopy(state)

        report = simulate_dynamic_board(state, "s1")
        self.assertIsInstance(report, dict)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertIn("final_board", report)
        self.assertIn("performance", report)
        self.assertEqual(state.board, state_copy.board)
        self.assertEqual(
            state.shooters["s1"].ammo, state_copy.shooters["s1"].ammo
        )

        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        with self.assertRaises(TypeError):
            simulate_dynamic_board("not-a-state", "s1")
        with self.assertRaises(TypeError):
            simulate_dynamic_board(None, "s1")
        with self.assertRaises(TypeError):
            simulate_dynamic_board(state, "s1", consume_state="yes")
        with self.assertRaises(ValueError):
            simulate_dynamic_board(state, "unknown")
        with self.assertRaises(ValueError):
            simulate_dynamic_board(state, "s1", max_shots=0)
        with self.assertRaises(ValueError):
            simulate_dynamic_board(state, "s1", max_shots=-3)
        with self.assertRaises(ValueError):
            simulate_dynamic_board(state, "s1", max_shots=True)

        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", True))


if __name__ == "__main__":
    unittest.main()
