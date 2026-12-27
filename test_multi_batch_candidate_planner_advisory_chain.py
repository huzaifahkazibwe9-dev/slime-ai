#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for multi_batch_candidate_planner.plan_multi_batch_candidates.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from multi_batch_candidate_planner import plan_multi_batch_candidates
from occupancy_mask import build_occupancy_mask


def _make_synthetic_candidate_state():
    """Minimal valid GameState with accessible groups for offline advisory testing."""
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


class MultiBatchCandidatePlannerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_candidate_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [
            ["cyan", "cyan", None],
            [None, "cyan", None],
            [None, None, None],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_multi_batch_candidate_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with plan_multi_batch_candidates
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (evidence_verified, live_execution_allowed,
        gameplay_actions_performed, game_taps_enabled, gameplay_verified remain False),
        inputs not mutated, occupancy provisional, and fail-closed
        TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        # Valid synthetic plan produces advisory result
        result = plan_multi_batch_candidates(self.state)
        self.assertFalse(result["evidence_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertIsInstance(result.get("status"), str)
        self.assertIsInstance(result.get("candidate_count"), int)
        self.assertIsInstance(result.get("best"), (dict, type(None)))
        self.assertTrue(result.get("source_state_unchanged", False))

        # Source inputs not mutated
        self.assertEqual(self.state, self.original_state)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        # Occupancy is provisional; no verification claimed

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any planning."""
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(None)
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates("not a GameState")
        with self.assertRaises(ValueError):
            plan_multi_batch_candidates(self.state, max_candidates=0)
        with self.assertRaises(ValueError):
            plan_multi_batch_candidates(self.state, max_candidates=-1)
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(self.state, max_candidates=True)
        with self.assertRaises(TypeError):
            plan_multi_batch_candidates(self.state, config="not a config")
