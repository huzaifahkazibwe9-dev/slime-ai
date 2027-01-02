#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining firing_observation.validate_observation
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
observation validation remains advisory (consistent_with_calibration does not
grant actual_firing_verified or gameplay access), readiness diagnostic-only,
occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from firing_observation import validate_observation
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
        id="synth-firing-observation-1",
        color="red",
        ammo=3,
        direction="up",
        x=10,
        y=35,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class FiringObservationReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain validate_observation -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Observation validation remains advisory / calibration-consistency only
        ok, msg = validate_observation(
            "bottom_1", "up", [10, 20], 40, 39, True
        )
        self.assertTrue(ok)
        self.assertIsInstance(msg, str)
        self.assertIn("consistent", msg.lower())
        # A single consistent observation does not claim full firing verification
        # or gameplay access; those flags live only in aggregate reports and
        # readiness checks, both of which stay false below.

        # Also confirm a non-directly-observed case is rejected without claiming success
        ok_unconfirmed, msg_unconfirmed = validate_observation(
            "bottom_1", "up", [10, 20], 40, 39, False
        )
        self.assertFalse(ok_unconfirmed)
        self.assertIsInstance(msg_unconfirmed, str)

        # 2. Chain to readiness assessment (diagnostic only)
        audit = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "shooter_capture_provenance_verified": False,
        }
        calibration = {"shooters": [], "timing_calibrated_to_game": False, "verified_by_user": False}
        identity = {"identity_verified": False}
        firing = {"actual_firing_verified": False}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # State still not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertFalse(self.state.colour_mappings_verified)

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
            validate_observation(123, "up", [10, 20], 40, 39, True)
        with self.assertRaises((TypeError, ValueError)):
            validate_observation("", "up", [10, 20], 40, 39, True)
        with self.assertRaises((TypeError, ValueError)):
            validate_observation("bottom_1", 123, [10, 20], 40, 39, True)
        with self.assertRaises((TypeError, ValueError)):
            validate_observation("bottom_1", "up", [10, 20], 40, 39, "yes")
        with self.assertRaises((TypeError, ValueError)):
            validate_observation("bottom_1", "up", "not-a-cell", 40, 39, True)
        with self.assertRaises((TypeError, ValueError)):
            validate_observation("bottom_1", "up", [10, 20], True, 39, True)
        with self.assertRaises((TypeError, ValueError)):
            validate_observation("bottom_1", "up", [10, 20], 40, True, True)

        with self.assertRaises((TypeError, ValueError)):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, "not-a-dict", {}, {}, {})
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
