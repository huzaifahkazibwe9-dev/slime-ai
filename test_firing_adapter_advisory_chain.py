#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for firing_adapter.evaluate_lane_target.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from firing_adapter import evaluate_lane_target
from game_state import GameState
from occupancy_mask import build_occupancy_mask
import main


class FiringAdapterAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        # Minimal synthetic board for GameState
        self.board = [
            ["cyan", None],
            [None, "white"],
        ]
        self.state = GameState(board=self.board)
        self.original_board = copy.deepcopy(self.board)
        # Independent board for occupancy
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_firing_adapter_advisory_chain(self):
        """Extend synthetic offline pipeline with evaluate_lane_target
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (no gameplay_actions_performed/game_taps_enabled/
        evidence_verified claimed), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        # Valid synthetic evaluation produces advisory result
        result = evaluate_lane_target(self.state, "top_down", 0, shooter_colour="cyan")
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertIn("simulator_direction", result)
        self.assertIn("lane", result)
        self.assertIn("entry_cell", result)
        self.assertEqual(result["simulator_direction"], "top_down")
        self.assertEqual(result["lane"], 0)
        self.assertFalse(result.get("gameplay_actions_performed", False))
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("evidence_verified", False))

        # Source inputs not mutated
        self.assertEqual(self.state.board, self.original_board)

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
        with self.assertRaises(TypeError):
            evaluate_lane_target("not-a-state", "top_down", 0)

        with self.assertRaises(TypeError):
            evaluate_lane_target(None, "top_down", 0)

        with self.assertRaises(TypeError):
            evaluate_lane_target(self.state, 123, 0)  # non-string direction

        with self.assertRaises(ValueError):
            evaluate_lane_target(self.state, "diagonal", 0)

        with self.assertRaises(TypeError):
            evaluate_lane_target(self.state, "top_down", True)  # bool rejected

        with self.assertRaises(TypeError):
            evaluate_lane_target(self.state, "top_down", 1.5)  # non-int

        with self.assertRaises(ValueError):
            evaluate_lane_target(self.state, "top_down", -1)

        with self.assertRaises(ValueError):
            evaluate_lane_target(self.state, "top_down", 999)  # out of range

        with self.assertRaises(TypeError):
            evaluate_lane_target(self.state, "top_down", 0, shooter_colour=True)

        with self.assertRaises(TypeError):
            evaluate_lane_target(self.state, "top_down", 0, shooter_colour="")


if __name__ == "__main__":
    unittest.main()
