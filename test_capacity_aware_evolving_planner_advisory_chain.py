#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from occupancy_mask import build_occupancy_mask


def _make_synthetic_state():
    """Minimal valid GameState for offline advisory testing."""
    return GameState(
        board=[
            ["cyan", None],
            [None, "cyan"],
        ],
        shooters={
            "S1": Shooter(
                "S1", "cyan", 1, "right", -1, 0,
                accessible=True, group_id="S1",
            ),
        },
    )


class CapacityAwareEvolvingPlannerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_capacity_aware_evolving_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with plan_capacity_aware_evolving_schedule
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (game_taps_enabled, evidence_verified,
        live_execution_allowed and live_level_completion_verified remain False),
        inputs not mutated, occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        # Valid synthetic state produces advisory schedule
        result = plan_capacity_aware_evolving_schedule(
            self.state,
            max_nodes=20,
            beam_width=8,
        )
        self.assertIs(result.get("game_taps_enabled"), False)
        self.assertIs(result.get("gameplay_verified"), False)
        self.assertFalse(result.get("evidence_verified", False))
        self.assertFalse(result.get("live_execution_allowed", False))
        self.assertFalse(result.get("live_level_completion_verified", False))
        self.assertFalse(result.get("full_level_complete", False))
        self.assertIsInstance(result.get("blockers"), list)
        self.assertTrue(result.get("source_state_unchanged", False))
        self.assertIsInstance(result.get("batches"), list)

        # Input state not mutated
        self.assertEqual(self.state, self.original_state)

        # Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)
        self.assertGreaterEqual(occupancy["foreground_total"], 0)

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(None)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule("not-a-state")
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.state, max_nodes="bad")
        with self.assertRaises(ValueError):
            plan_capacity_aware_evolving_schedule(self.state, max_nodes=0)
        with self.assertRaises(TypeError):
            plan_capacity_aware_evolving_schedule(self.state, board_plan="not-a-dict")


if __name__ == "__main__":
    unittest.main()
