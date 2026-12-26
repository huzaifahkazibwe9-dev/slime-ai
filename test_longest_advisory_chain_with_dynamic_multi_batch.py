#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → dynamic_board_simulator.simulate_dynamic_board → dynamic_multi_batch.simulate_dynamic_multi_batch.

Extends the longest pure in-memory advisory chain with dynamic_multi_batch.simulate_dynamic_multi_batch
on a synthetic incomplete GameState and simple batches.
Confirms structural results only, source_state_unchanged=True, all verification flags remain false,
no mutation of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from dynamic_board_simulator import simulate_dynamic_board
from dynamic_multi_batch import simulate_dynamic_multi_batch
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-mb-1",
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


class LongestAdvisoryChainDynamicMultiBatchTests(unittest.TestCase):
    def test_dynamic_multi_batch_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior step reference: dynamic board sim (structural only)
        dyn_result = simulate_dynamic_board(state, "synth-mb-1")
        self.assertIsInstance(dyn_result, dict)
        self.assertTrue(dyn_result.get("source_state_unchanged", False))
        self.assertFalse(dyn_result.get("gameplay_actions_performed", True))
        self.assertFalse(dyn_result.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        # New extension: dynamic multi-batch
        batches = [{"groups": ["synth-mb-1"]}]
        config = SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4)
        result = simulate_dynamic_multi_batch(state, batches, config)

        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertTrue(result.get("source_state_unchanged", False))
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("full_level_complete", True))
        self.assertFalse(result.get("live_level_completion_verified", True))
        self.assertFalse(result.get("conveyor_timing_calibrated", True))

        # No mutation of source
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_dynamic_multi_batch_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(None, [])
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, None)
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, "not_list")
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, [], config="bad")
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
