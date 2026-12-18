#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining conveyor_geometry.calculate_firing_geometry
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
geometry result remains advisory (game_taps_enabled and verified_screen_position
remain false, no gameplay verification claimed), readiness diagnostic-only,
occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from conveyor_geometry import calculate_firing_geometry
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
        id="synth-conveyor-geometry-1",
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


class ConveyorGeometryReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.screen_center = (540, 1110)
        self.segment = "bottom"
        self.image_size = (1080, 2220)
        self.board_bounds = (201, 431, 881, 1113)
        self.grid_size = (35, 35)
        self.original_center = copy.deepcopy(self.screen_center)
        self.original_size = copy.deepcopy(self.image_size)
        self.original_bounds = copy.deepcopy(self.board_bounds)
        self.original_grid = copy.deepcopy(self.grid_size)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain geometry calculation -> readiness -> occupancy on pure synthetic data."""
        # 1. Geometry result remains advisory
        result = calculate_firing_geometry(
            screen_center=self.screen_center,
            segment=self.segment,
            image_size=self.image_size,
            board_bounds=self.board_bounds,
            grid_size=self.grid_size,
            position_verified=False,
        )
        self.assertIsInstance(result, dict)
        self.assertEqual(result["segment"], self.segment)
        self.assertIn("direction", result)
        self.assertIn("first_board_cell", result)
        self.assertIn("origin", result)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["verified_screen_position"])
        self.assertTrue(result["verified_direction"])  # candidate geometry only
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertNotIn("actual_firing_verified", result)

        # Inputs not mutated
        self.assertEqual(self.screen_center, self.original_center)
        self.assertEqual(self.image_size, self.original_size)
        self.assertEqual(self.board_bounds, self.original_bounds)
        self.assertEqual(self.grid_size, self.original_grid)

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
        valid_center = (540, 1110)
        valid_size = (1080, 2220)

        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry(None, self.segment, valid_size)
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry("not-a-pair", self.segment, valid_size)
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry(valid_center, 123, valid_size)
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry(valid_center, "diagonal", valid_size)
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry(valid_center, self.segment, (0, 2220))
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry(valid_center, self.segment, valid_size, board_bounds=(1, 2, 3))
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry((540, True), self.segment, valid_size)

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
