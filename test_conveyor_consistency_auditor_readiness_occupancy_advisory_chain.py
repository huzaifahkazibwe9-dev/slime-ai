#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining conveyor_consistency_auditor.build_consistency_report
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
consistency report remains advisory (no gameplay verification claimed), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from conveyor_consistency_auditor import build_consistency_report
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
        id="synth-conveyor-consistency-1",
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


def make_valid_inputs():
    """Minimal valid synthetic timeline and original observations for consistency report."""
    original = {
        "bottom_1": {"position_id": "bottom_1", "ammo": 10, "colour": "white"},
        "right_2": {"position_id": "right_2", "ammo": 8, "colour": "white"},
        "top_2": {"position_id": "top_2", "ammo": 5, "colour": "white"},
        "left_1": {"position_id": "left_1", "ammo": 5, "colour": "white"},
        "bottom_2": {"position_id": "bottom_2", "ammo": 12, "colour": "blue"},
        "right_1": {"position_id": "right_1", "ammo": 9, "colour": "blue"},
        "top_1": {"position_id": "top_1", "ammo": 4, "colour": "blue"},
        "left_2": {"position_id": "left_2", "ammo": 0, "colour": "blue"},
    }
    snapshots = [
        {
            "side": "bottom",
            "white_candidate": copy.deepcopy(original["bottom_1"]),
            "blue_cyan_candidate": copy.deepcopy(original["bottom_2"]),
        },
        {
            "side": "right",
            "white_candidate": copy.deepcopy(original["right_2"]),
            "blue_cyan_candidate": copy.deepcopy(original["right_1"]),
        },
        {
            "side": "top",
            "white_candidate": copy.deepcopy(original["top_2"]),
            "blue_cyan_candidate": copy.deepcopy(original["top_1"]),
        },
        {
            "side": "left",
            "white_candidate": copy.deepcopy(original["left_1"]),
            "blue_cyan_candidate": copy.deepcopy(original["left_2"]),
        },
    ]
    timeline = {
        "sequence": ["bottom", "right", "top", "left"],
        "snapshots": snapshots,
        "sequence_confirmed_by_user": False,
        "timestamps_known": False,
    }
    return timeline, original


class ConveyorConsistencyAuditorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.timeline, self.original = make_valid_inputs()
        self.original_timeline = copy.deepcopy(self.timeline)
        self.original_observations = copy.deepcopy(self.original)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain consistency report -> readiness -> occupancy on pure synthetic data."""
        # 1. Consistency report remains advisory
        report = build_consistency_report(self.timeline, self.original)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["report_type"], "conveyor_consistency_audit")
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(report["overall_status"], "CONSISTENT_CANDIDATE_DATA")
        self.assertIn("limitations", report)
        # Explicit False is required (stronger than absence).

        # Inputs not mutated
        self.assertEqual(self.timeline, self.original_timeline)
        self.assertEqual(self.original, self.original_observations)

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
            build_consistency_report(None, self.original)
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report("not-a-dict", self.original)
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report(self.timeline, None)
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report(self.timeline, "not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            bad_timeline = copy.deepcopy(self.timeline)
            bad_timeline["snapshots"] = "not-a-list"
            build_consistency_report(bad_timeline, self.original)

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
