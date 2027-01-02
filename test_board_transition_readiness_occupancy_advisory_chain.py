#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining board_transition_auditor.audit_transition
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms board transition audit remains advisory (valid structural report only;
no gameplay_verified or game_taps_enabled claimed), readiness assessment stays
diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true), occupancy provisional (verified=False), inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.
"""

import copy
import unittest

from board_transition_auditor import audit_transition
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour] * size for _ in range(size)]


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-board-trans-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class BoardTransitionReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.before = _make_synthetic_board()
        self.after = _make_synthetic_board()
        # One removal for a valid structural transition
        self.after[0][0] = None
        self.original_before = copy.deepcopy(self.before)
        self.original_after = copy.deepcopy(self.after)
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = _make_synthetic_board()
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_board_transition_readiness_occupancy_advisory_chain(self):
        """Chain board transition audit to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms transition report remains advisory (structural valid only;
        no gameplay flags), readiness remains diagnostic-only (game_taps_enabled
        and autonomous_play_ready false, diagnostic_ready true), occupancy
        provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED
        remains False, and fail-closed TypeError/ValueError on malformed inputs.
        """
        # 1. Board transition audit (advisory structural check only)
        report = audit_transition(self.before, self.after)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["valid"])
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["removed"], 1)
        self.assertEqual(report["added"], 0)
        self.assertEqual(report["recoloured"], 0)
        # Explicit fail-closed: no gameplay verification claimed
        self.assertIn("gameplay_verified", report)
        self.assertFalse(report["gameplay_verified"])
        self.assertIn("game_taps_enabled", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("board_transition_verified", report)
        self.assertFalse(report["board_transition_verified"])
        self.assertEqual(self.before, self.original_before)
        self.assertEqual(self.after, self.original_after)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "board_transition_advisory": True,
            "transition_valid": report["valid"],
            "removed": report["removed"],
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_state_board)

        # 3. Occupancy mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(None, self.after)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(self.before, "not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([[1]], [[None]])  # non-string cell
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})  # bad state
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, None, {}, {}, {})  # bad audit
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
