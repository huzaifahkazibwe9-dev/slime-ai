#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining conveyor_timeline.build_timeline_report
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
timeline report remains advisory (no gameplay verification claimed), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from conveyor_timeline import build_timeline_report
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
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-conveyor-timeline-1",
        color="red",
        ammo=3,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


def _make_synthetic_observations():
    """Minimal valid observations dict covering the eight required positions."""
    positions = [
        "bottom_1", "right_2", "top_2", "left_1",
        "bottom_2", "right_1", "top_1", "left_2",
    ]
    return {
        pos: {"position_id": pos, "ammo": 4, "colour": "white" if "1" in pos else "blue"}
        for pos in positions
    }


class ConveyorTimelineReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.observations = _make_synthetic_observations()
        self.original_observations = copy.deepcopy(self.observations)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain timeline report -> readiness -> occupancy on pure synthetic data."""
        # 1. Timeline remains advisory
        report = build_timeline_report(self.observations)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertFalse(report.get("identity_verified", True))
        self.assertFalse(report.get("timestamps_known", True))
        self.assertIn("sequence", report)
        self.assertIn("snapshots", report)
        self.assertEqual(len(report["snapshots"]), 4)

        # Observations not mutated
        self.assertEqual(self.observations, self.original_observations)

        # 2. Chain to diagnostic readiness (empty evidence dicts)
        readiness = assess(
            self.state,
            {},  # audit
            {},  # calibration
            {},  # identity
            {},  # firing
        )
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # State still not mutated
        self.assertEqual(self.state.board, self.original_state.board)

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 35)
        self.assertIn("mask", occupancy)
        self.assertIn("foreground_counts", occupancy)

        # Board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            build_timeline_report(None)
        with self.assertRaises((TypeError, ValueError)):
            build_timeline_report("not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            build_timeline_report({"bad": "not-a-dict"})
        with self.assertRaises((TypeError, ValueError)):
            bad = _make_synthetic_observations()
            bad["bottom_1"]["ammo"] = -1
            build_timeline_report(bad)
        with self.assertRaises((TypeError, ValueError)):
            bad = _make_synthetic_observations()
            del bad["top_1"]
            build_timeline_report(bad)

        with self.assertRaises((TypeError, ValueError)):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Still no taps
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
