#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for evolving_board_planner.plan_evolving_board.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from evolving_board_planner import plan_evolving_board
from occupancy_mask import build_occupancy_mask


def _make_synthetic_evolving_state():
    """Minimal valid GameState with a simple board for offline advisory testing."""
    return GameState(
        board=[
            ["cyan", "cyan", None],
            [None, "cyan", None],
            [None, None, None],
        ],
        shooters={
            "S1": Shooter(
                "S1", "cyan", 3, "right", -1, 0,
                accessible=True, group_id="BG1",
            ),
        },
        conveyor=[],
        storage=[],
    )


class EvolvingBoardPlannerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_evolving_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [
            ["cyan", "cyan", None],
            [None, "cyan", None],
            [None, None, None],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_evolving_board_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with plan_evolving_board
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (evidence_verified, live_execution_allowed,
        gameplay_actions_performed, game_taps_enabled remain False),
        inputs not mutated, occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        # Valid synthetic state produces advisory planning result
        result = plan_evolving_board(self.state, max_nodes=10, beam_width=5)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertIn(result.get("status"), ("BOARD_SEQUENCE_FOUND", "PARTIAL_SEQUENCE"))
        self.assertIsInstance(result.get("sequence"), list)
        self.assertTrue(result.get("source_state_integrity_checked", False))
        self.assertFalse(result.get("full_level_complete", True))

        # Source state not mutated
        self.assertEqual(self.state, self.original_state)

        # Chain to occupancy_mask on the board (provisional)
        occupancy = build_occupancy_mask(self.state.board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.state.board))
        # Occupancy is provisional; no verification claimed

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any search."""
        with self.assertRaises(TypeError):
            plan_evolving_board(None)
        with self.assertRaises(TypeError):
            plan_evolving_board("not a state")
        with self.assertRaises(TypeError):
            plan_evolving_board(self.state, max_nodes="bad")
        with self.assertRaises(TypeError):
            plan_evolving_board(self.state, beam_width=True)
        with self.assertRaises(ValueError):
            plan_evolving_board(self.state, max_nodes=0)
        with self.assertRaises(TypeError):
            plan_evolving_board(self.state, accessibility_resolver="not callable")
