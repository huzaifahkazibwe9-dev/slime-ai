#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for firing_evaluator.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState
from firing_evaluator import evaluate_firing_target, trace_firing_path
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state():
    """Minimal GameState for offline advisory testing."""
    return GameState(
        board=[
            ["cyan", "cyan", None],
            [None, "white", None],
            [None, None, "cyan"],
        ]
    )


class FiringEvaluatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_board = copy.deepcopy(self.state.board)
        self.occupancy_board = copy.deepcopy(self.state.board)
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_firing_evaluator_advisory_chain(self):
        """Extend synthetic offline pipeline with firing_evaluator.evaluate_firing_target
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory result (no gameplay flags claimed), inputs not mutated,
        occupancy provisional, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        # Valid synthetic evaluation produces advisory result
        result = evaluate_firing_target(self.state, (0, 0), "down", shooter_colour="cyan")
        self.assertIsInstance(result, dict)
        self.assertIn("found", result)
        self.assertIn("status", result)
        self.assertIn("colour_match", result)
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
            evaluate_firing_target("not-a-state", (0, 0), "down")

        with self.assertRaises(TypeError):
            evaluate_firing_target(None, (0, 0), "down")

        with self.assertRaises(TypeError):
            evaluate_firing_target(self.state, "not-a-pair", "down")

        with self.assertRaises(TypeError):
            evaluate_firing_target(self.state, (0, True), "down")  # bool rejected

        with self.assertRaises(ValueError):
            evaluate_firing_target(self.state, (0, 0), "diagonal")

        with self.assertRaises(TypeError):
            evaluate_firing_target(self.state, (0, 0), "down", shooter_colour=True)

        with self.assertRaises(TypeError):
            evaluate_firing_target(self.state, (0, 0), "down", shooter_colour="")

        # Trace also fails closed
        with self.assertRaises(TypeError):
            trace_firing_path("not-a-state", (0, 0), "down")


if __name__ == "__main__":
    unittest.main()
