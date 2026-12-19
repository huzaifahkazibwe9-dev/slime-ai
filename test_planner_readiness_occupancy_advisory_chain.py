#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining planner.evaluate_group
and planner.available_groups to readiness_coordinator.assess and
occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
group scoring and enumeration remain advisory (do not grant gameplay access or
verified labels), readiness diagnostic-only, occupancy provisional, inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from planner import evaluate_group, available_groups
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState with an accessible bonded pair."""
    board = _make_synthetic_board(size)
    a = Shooter(
        id="synth-plan-A",
        color="red",
        ammo=3,
        direction="up",
        x=1,
        y=35,
        accessible=True,
        bonded_ids=["synth-plan-B"],
    )
    b = Shooter(
        id="synth-plan-B",
        color="blue",
        ammo=2,
        direction="up",
        x=2,
        y=35,
        accessible=True,
        bonded_ids=["synth-plan-A"],
    )
    state = GameState(board=board, shooters={a.id: a, b.id: b})
    state.colour_mappings_verified = False
    return state


class PlannerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain evaluate_group/available_groups -> readiness.assess -> occupancy."""
        # 1. Group scoring remains advisory (integer score only)
        group = ("synth-plan-A", "synth-plan-B")
        score = evaluate_group(self.state, group)
        self.assertIsInstance(score, int)
        self.assertGreaterEqual(score, 0)
        # Both shooters match board colours and have ammo -> score should be positive
        self.assertGreaterEqual(score, 20)

        # Available groups enumeration (advisory structural listing)
        groups = list(available_groups(self.state))
        self.assertIsInstance(groups, list)
        self.assertTrue(any(set(g) == set(group) for g in groups))

        # 2. Chain to diagnostic-only readiness
        audit = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "shooter_capture_provenance_verified": False,
        }
        readiness = assess(self.state, audit, {}, {}, {})
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(readiness.get("game_taps_enabled", False))
        self.assertFalse(readiness.get("gameplay_verified", False))
        self.assertFalse(readiness.get("live_execution_allowed", False))

        # 3. Occupancy mask remains provisional
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            {sid: (s.ammo, s.color, list(s.bonded_ids))
             for sid, s in self.state.shooters.items()},
            {sid: (s.ammo, s.color, list(s.bonded_ids))
             for sid, s in self.original_state.shooters.items()},
        )
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_and_empty_groups_remain_advisory(self):
        """Malformed assess inputs fail closed; empty groups score zero."""
        # Empty group -> score 0 (advisory)
        self.assertEqual(evaluate_group(self.state, ()), 0)

        # assess fail-closed
        with self.assertRaises(TypeError):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, "not-dict", {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, "not-dict", {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, {}, "not-dict", {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, {}, {}, "not-dict")

        # occupancy fail-closed
        with self.assertRaises(TypeError):
            build_occupancy_mask("not-a-board")
        with self.assertRaises(ValueError):
            build_occupancy_mask([])

        # State with no accessible shooters yields no groups
        empty_state = GameState(
            board=_make_synthetic_board(),
            shooters={
                "locked": Shooter(
                    id="locked",
                    color="red",
                    ammo=1,
                    accessible=False,
                )
            },
        )
        self.assertEqual(list(available_groups(empty_state)), [])

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_score_ignores_missing_board_colours_without_gameplay_flags(self):
        """Shooters whose colour is absent from the board score only ammo points."""
        state = copy.deepcopy(self.state)
        # Clear all red from board so synth-plan-A colour is absent
        for y in range(len(state.board)):
            for x in range(len(state.board[0])):
                if state.board[y][x] == "red":
                    state.board[y][x] = "cyan"
        score = evaluate_group(state, ("synth-plan-A", "synth-plan-B"))
        # A: no colour match (+0), ammo>0 (+2); B: blue present (+10), ammo>0 (+2)
        self.assertEqual(score, 14)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
