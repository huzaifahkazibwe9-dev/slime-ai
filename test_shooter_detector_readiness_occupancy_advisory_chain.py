#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining shooter_detector.validate_panel_image_size
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
panel size validation remains advisory (does not grant shooter identity, colour
truth, or gameplay access), readiness diagnostic-only, occupancy provisional,
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed
inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from shooter_detector import validate_panel_image_size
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
        id="synth-shooter-detector-1",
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


class ShooterDetectorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain validate_panel_image_size -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Panel size validation remains advisory / dimension-check only
        ok = validate_panel_image_size(1536, 999)
        self.assertTrue(ok)
        ok = validate_panel_image_size(830, 540)
        self.assertTrue(ok)

        # 2. Chain to diagnostic-only readiness
        audit = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "shooter_capture_provenance_verified": False,
        }
        calibration = {}
        identity = {}
        firing = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(readiness.get("game_taps_enabled", False))
        self.assertIn("checks", readiness)

        # State not mutated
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
            validate_panel_image_size("1536", 999)
        with self.assertRaises((TypeError, ValueError)):
            validate_panel_image_size(1536, "999")
        with self.assertRaises((TypeError, ValueError)):
            validate_panel_image_size(0, 999)
        with self.assertRaises((TypeError, ValueError)):
            validate_panel_image_size(1536, -1)
        with self.assertRaises((TypeError, ValueError)):
            validate_panel_image_size(True, 999)
        with self.assertRaises((TypeError, ValueError)):
            validate_panel_image_size(1080, 2220)  # bad aspect ratio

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
