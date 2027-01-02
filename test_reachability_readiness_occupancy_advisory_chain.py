#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining reachability_auditor.trace_lane
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms reachability lane analysis remains advisory (structural status report only;
no gameplay_verified or game_taps_enabled claimed), readiness assessment stays
diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true), occupancy provisional (verified=False), inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.
"""

import copy
import unittest

from reachability_auditor import trace_lane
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
    shooter = Shooter(id="synth-reach-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class ReachabilityReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        # One matching cell for a valid structural lane
        self.board[0][0] = "red"
        self.original_board = copy.deepcopy(self.board)
        self.first_cell = (0, 0)
        self.direction = "right"
        self.target_colour = "red"
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = _make_synthetic_board()
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_reachability_readiness_occupancy_advisory_chain(self):
        """Chain reachability lane analysis to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms lane report remains advisory (structural status only;
        no gameplay flags), readiness remains diagnostic-only (game_taps_enabled
        and autonomous_play_ready false, diagnostic_ready true), occupancy
        provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED
        remains False, and fail-closed TypeError/ValueError on malformed inputs.
        """
        # 1. Reachability lane analysis (advisory structural check only)
        report = trace_lane(self.board, self.first_cell, self.direction, self.target_colour)
        self.assertIsInstance(report, dict)
        self.assertIn(report["status"], (
            "EXPOSED_MATCHING_RUN",
            "NO_MATCHING_TILES",
            "BLOCKED_BY_DIFFERENT_COLOUR",
            "MATCHING_RUN_THEN_BLOCKED",
        ))
        self.assertEqual(report["target_colour"], self.target_colour)
        self.assertIsInstance(report["exposed_matching_cells"], list)
        self.assertGreaterEqual(report["lane_length"], 1)
        # No gameplay verification claimed
        self.assertNotIn("gameplay_verified", report)
        self.assertNotIn("game_taps_enabled", report)
        self.assertEqual(self.board, self.original_board)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "reachability_advisory": True,
            "lane_status": report["status"],
            "exposed_matching_count": report.get("exposed_matching_count", 0),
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
            trace_lane(None, self.first_cell, self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.board, "not-a-cell", self.direction, self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane(self.board, self.first_cell, "invalid-dir", self.target_colour)
        with self.assertRaises((TypeError, ValueError)):
            trace_lane([[1]], (0, 0), "right", "red")  # non-string cell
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
