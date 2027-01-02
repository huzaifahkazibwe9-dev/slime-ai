#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for decision_planner.plan_next_decision.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from occupancy_mask import build_occupancy_mask
from game_state import GameState
import main


def _make_synthetic_state(size=35, colour="cyan"):
    """Minimal valid GameState with a rectangular colour board."""
    board = [[colour] * size for _ in range(size)]
    return GameState(board=board)


class DecisionPlannerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_board = copy.deepcopy(self.state.board)

    def test_synthetic_plan_next_decision_advisory_chain(self):
        """Extend synthetic offline pipeline with decision_planner.plan_next_decision
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (game_taps_enabled, gameplay_verified, actions_performed false),
        inputs not mutated, occupancy provisional (verified=False),
        and fail-closed TypeError on invalid inputs. No private fixtures.
        Offline/advisory only.
        """
        report = plan_next_decision(self.state)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["actions_performed"])
        self.assertTrue(report["ordinary_move_evidence_gated"])
        self.assertIsNone(report.get("powerup_advice"))

        # Inputs are never mutated
        self.assertEqual(self.state.board, self.original_board)

        # Chain board to occupancy_mask
        occupancy = build_occupancy_mask(self.state.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            plan_next_decision(None)
        with self.assertRaises(TypeError):
            plan_next_decision("not-a-state")
        with self.assertRaises(TypeError):
            plan_next_decision({"board": self.original_board})
        with self.assertRaises(TypeError):
            plan_next_decision(self.state, planning_report="not-a-dict")
        with self.assertRaises(TypeError):
            plan_next_decision(self.state, identity_audit=123)
        with self.assertRaises(TypeError):
            plan_next_decision(self.state, candidate_report=[])
        with self.assertRaises(TypeError):
            plan_next_decision(self.state, snapshot_report=True)

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("gameplay_verified", False))
        self.assertFalse(report.get("live_execution_allowed", False))


if __name__ == "__main__":
    unittest.main()
