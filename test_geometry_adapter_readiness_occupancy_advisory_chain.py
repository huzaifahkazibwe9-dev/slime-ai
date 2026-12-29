#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining geometry_adapter.apply_geometry
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
geometry application remains advisory (accessible remains False; no gameplay
access granted; no verified flags claimed), readiness diagnostic-only, occupancy
provisional, intended geometry fields updated only, other inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from geometry_adapter import apply_geometry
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
        id="synth-geometry-adapter-1",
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


class GeometryAdapterReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.shooter = Shooter(
            id="synth-geom-1",
            color="cyan",
            ammo=5,
            direction="up",
            x=0,
            y=0,
            accessible=False,
        )
        self.original_shooter_fields = {
            "x": self.shooter.x,
            "y": self.shooter.y,
            "direction": self.shooter.direction,
            "accessible": self.shooter.accessible,
            "screen_center": getattr(self.shooter, "screen_center", None),
            "screen_center_verified": getattr(self.shooter, "screen_center_verified", False),
        }
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.screen_center = [400, 1500]
        self.image_size = [1080, 2220]

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain geometry application -> readiness -> occupancy on pure synthetic data."""
        # 1. Geometry application remains advisory (no access granted)
        result = apply_geometry(
            self.shooter,
            self.screen_center,
            "bottom",
            self.image_size,
            position_verified=True,
        )
        self.assertIsInstance(result, dict)
        self.assertIn("origin", result)
        self.assertIn("direction", result)
        # Intended mutation only; never grants gameplay access
        self.assertFalse(self.shooter.accessible)
        self.assertTrue(self.shooter.screen_center_verified)
        self.assertEqual(self.shooter.screen_center, tuple(self.screen_center))
        self.assertEqual(self.shooter.direction, result["direction"])
        self.assertEqual((self.shooter.x, self.shooter.y), result["origin"])
        # No verified/gameplay flags claimed on result
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("live_execution_allowed", False))
        self.assertFalse(result.get("actual_firing_verified", False))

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
        """Fail closed before any side effects on bad inputs."""
        with self.assertRaises((TypeError, ValueError)):
            apply_geometry(None, self.screen_center, "bottom", self.image_size, True)
        with self.assertRaises((TypeError, ValueError)):
            apply_geometry("not-a-shooter", self.screen_center, "bottom", self.image_size, True)
        with self.assertRaises((TypeError, ValueError)):
            apply_geometry(self.shooter, self.screen_center, "unknown", self.image_size, True)
        with self.assertRaises((TypeError, ValueError)):
            apply_geometry(self.shooter, self.screen_center, "bottom", self.image_size, False)

        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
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
