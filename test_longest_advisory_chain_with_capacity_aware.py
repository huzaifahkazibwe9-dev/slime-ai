#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → evolving_board_planner.plan_evolving_board → capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule.

Extends the longest pure in-memory advisory chain with capacity-aware packing of the evolving board plan
on a synthetic incomplete GameState.
Confirms structural results only, source state unchanged, all verification flags remain false,
no mutation of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from evolving_board_planner import plan_evolving_board
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-cap-1",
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


class LongestAdvisoryChainCapacityAwareTests(unittest.TestCase):
    def test_capacity_aware_evolving_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior step reference: evolving board planner (structural only)
        ev_result = plan_evolving_board(state, max_nodes=10, beam_width=5)
        self.assertIsInstance(ev_result, dict)
        self.assertFalse(ev_result.get("evidence_verified", True))
        self.assertFalse(ev_result.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        # New extension: capacity-aware evolving schedule
        config = SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4)
        result = plan_capacity_aware_evolving_schedule(
            state,
            config=config,
            max_nodes=10,
            beam_width=5,
        )

        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertIn("engine", result)
        self.assertEqual(result.get("engine"), "capacity_aware_evolving_schedule_v1")
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertIs(result.get("game_taps_enabled"), False)
        self.assertIs(result.get("gameplay_verified"), False)
        self.assertFalse(result.get("full_level_complete", True))
        self.assertFalse(result.get("live_level_completion_verified", True))
        self.assertTrue(result.get("source_state_unchanged", False))
        self.assertTrue(result.get("source_state_integrity_checked", False))

        # No mutation of source
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_capacity_aware_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(None)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(state, max_nodes="bad")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(state, accessibility_resolver="not_callable")
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(state, max_nodes=0)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(state, config="not_config")
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
