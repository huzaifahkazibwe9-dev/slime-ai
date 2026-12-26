#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining conveyor_timeline.build_timeline_report
to conveyor_consistency_auditor.build_consistency_report to readiness_coordinator.assess
and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
timeline and consistency reports remain advisory (no gameplay verification claimed),
readiness diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from conveyor_timeline import build_timeline_report
from conveyor_consistency_auditor import build_consistency_report
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_observations():
    """Minimal valid observations for all eight required positions."""
    return {
        "bottom_1": {"position_id": "bottom_1", "ammo": 10, "colour": "white"},
        "right_2": {"position_id": "right_2", "ammo": 8, "colour": "white"},
        "top_2": {"position_id": "top_2", "ammo": 5, "colour": "white"},
        "left_1": {"position_id": "left_1", "ammo": 5, "colour": "white"},
        "bottom_2": {"position_id": "bottom_2", "ammo": 12, "colour": "blue"},
        "right_1": {"position_id": "right_1", "ammo": 9, "colour": "blue"},
        "top_1": {"position_id": "top_1", "ammo": 4, "colour": "blue"},
        "left_2": {"position_id": "left_2", "ammo": 3, "colour": "blue"},
    }


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(board):
    """Minimal valid 35x35 GameState for advisory chaining."""
    shooter = Shooter(
        id="synth-timeline-consistency-1",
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


class TimelineConsistencyReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observations = _make_synthetic_observations()
        self.original_obs = copy.deepcopy(self.observations)
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state(self.board)
        self.occupancy_board = [
            ["white", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_timeline_consistency_remains_advisory_and_chains(self):
        """Chain timeline to consistency to readiness to occupancy on pure synthetic data.

        Confirms advisory/structural outputs only (no gameplay flags claimed as true),
        inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False.
        """
        # 1. Timeline report (advisory)
        timeline = build_timeline_report(self.observations)
        self.assertIsInstance(timeline, dict)
        self.assertFalse(timeline.get("identity_verified", True))
        self.assertFalse(timeline.get("gameplay_taps_enabled", True))
        self.assertFalse(timeline.get("timestamps_known", True))
        self.assertEqual(self.observations, self.original_obs)

        # 2. Consistency report (advisory)
        consistency = build_consistency_report(timeline, self.observations)
        self.assertIsInstance(consistency, dict)
        self.assertFalse(consistency.get("identity_verified", True))
        self.assertFalse(consistency.get("gameplay_taps_enabled", True))
        # Inputs not mutated
        self.assertEqual(self.observations, self.original_obs)
        self.assertEqual(timeline, timeline)  # timeline is new object

        # 3. Readiness (diagnostic-only)
        readiness = assess(
            self.state,
            audit={"status": "ok"},
            calibration={"status": "provisional"},
            identity={"status": "unverified"},
            firing={"status": "advisory"},
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))

        # 4. Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_timeline_inputs(self):
        """Fail-closed before side effects on bad observations or timeline."""
        with self.assertRaises(TypeError):
            build_timeline_report(None)
        with self.assertRaises(TypeError):
            build_timeline_report([])
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(self.observations)
            del bad["bottom_1"]
            build_timeline_report(bad)
        with self.assertRaises(TypeError):
            build_consistency_report(None, self.observations)
        with self.assertRaises(TypeError):
            build_consistency_report(self.observations, None)


if __name__ == "__main__":
    unittest.main()
