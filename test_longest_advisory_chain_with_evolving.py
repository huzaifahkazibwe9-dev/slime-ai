#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → dynamic_multi_batch.simulate_dynamic_multi_batch → evolving_board_planner.plan_evolving_board.

Extends the longest pure in-memory advisory chain with evolving_board_planner.plan_evolving_board
on a synthetic incomplete GameState.
Confirms structural results only, source state unchanged, all verification flags remain false,
no mutation of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from dynamic_multi_batch import simulate_dynamic_multi_batch
from evolving_board_planner import plan_evolving_board
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-ev-1",
        color="red",
        ammo=2,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class LongestAdvisoryChainEvolvingTests(unittest.TestCase):
    def test_evolving_board_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior step reference: dynamic multi-batch (structural only)
        batches = [{"groups": ["synth-ev-1"]}]
        config = SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4)
        mb_result = simulate_dynamic_multi_batch(state, batches, config)
        self.assertIsInstance(mb_result, dict)
        self.assertTrue(mb_result.get("source_state_unchanged", False))
        self.assertFalse(mb_result.get("gameplay_actions_performed", True))
        self.assertFalse(mb_result.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        # New extension: evolving board planner
        result = plan_evolving_board(state, max_nodes=10, beam_width=5)

        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("full_level_complete", True))

        # No mutation of source
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_evolving_board_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        with self.assertRaises(TypeError):
            plan_evolving_board(None)
        with self.assertRaises(TypeError):
            plan_evolving_board(state, max_nodes="bad")
        with self.assertRaises(TypeError):
            plan_evolving_board(state, accessibility_resolver="not_callable")
        with self.assertRaises(ValueError):
            plan_evolving_board(state, max_nodes=0)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
