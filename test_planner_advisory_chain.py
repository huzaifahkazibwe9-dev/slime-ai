#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for planner.plan_next_move.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from planner import plan_next_move
from occupancy_mask import build_occupancy_mask


def _make_synthetic_state():
    """Minimal valid GameState with accessible bonded shooters."""
    state = GameState(
        board=[["red", None], [None, "blue"]],
        level=1,
        shooters={
            "A": Shooter("A", "red", 10, accessible=True, bonded_ids=["B"]),
            "B": Shooter("B", "blue", 10, accessible=True, bonded_ids=["A"]),
        },
    )
    state.snapshot_id = "synthetic-snap"
    state.shooter_capture_provenance_verified = True
    return state


class PlannerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_board = copy.deepcopy(self.state.board)
        self.original_shooters = copy.deepcopy(self.state.shooters)
        # Separate board for occupancy (independent)
        self.occupancy_board = [
            ["cyan", None, "cyan"],
            [None, "cyan", None],
            ["cyan", None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with planner.plan_next_move
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory plan result (None on incomplete evidence; no gameplay_verified
        or game_taps_enabled claimed), inputs not mutated, occupancy provisional,
        and fail-closed TypeError on invalid data. No private fixtures. Offline/advisory only.
        """
        # Incomplete evidence produces advisory (no recommended group)
        result = plan_next_move(self.state)
        self.assertIsNone(result)

        # Explicit None reports also advisory
        result_none = plan_next_move(
            self.state,
            planning_report=None,
            identity_audit=None,
            candidate_report=None,
            snapshot_report=None,
        )
        self.assertIsNone(result_none)

        # Inputs are never mutated
        self.assertEqual(self.state.board, self.original_board)
        self.assertEqual(self.state.shooters, self.original_shooters)
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 3)
        self.assertEqual(occupancy["height"], 3)
        self.assertGreaterEqual(occupancy["foreground_total"], 0)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            plan_next_move(None)
        with self.assertRaises(TypeError):
            plan_next_move("not-a-state")
        with self.assertRaises(TypeError):
            plan_next_move({"board": []})
        with self.assertRaises(TypeError):
            plan_next_move(self.state, planning_report="not-a-dict")
        with self.assertRaises(TypeError):
            plan_next_move(self.state, identity_audit=[])
        with self.assertRaises(TypeError):
            plan_next_move(self.state, candidate_report=42)
        with self.assertRaises(TypeError):
            plan_next_move(self.state, snapshot_report=True)


if __name__ == "__main__":
    unittest.main()
