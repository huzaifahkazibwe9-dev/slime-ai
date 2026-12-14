#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for conveyor_geometry.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from conveyor_geometry import calculate_firing_geometry
from occupancy_mask import build_occupancy_mask
import main


class ConveyorGeometryAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.screen_center = (540, 1110)
        self.segment = "bottom"
        self.image_size = (1080, 2220)
        self.board_bounds = (201, 431, 881, 1113)
        self.grid_size = (35, 35)
        self.original_center = copy.deepcopy(self.screen_center)
        self.original_size = copy.deepcopy(self.image_size)
        self.original_bounds = copy.deepcopy(self.board_bounds)
        self.original_grid = copy.deepcopy(self.grid_size)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_conveyor_geometry_advisory_chain(self):
        """Extend synthetic offline pipeline with calculate_firing_geometry
        chained to occupancy_mask on pure in-memory synthetic inputs.
        Confirms advisory result (game_taps_enabled remains False,
        no gameplay verification claimed), inputs not mutated, occupancy
        provisional, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        result = calculate_firing_geometry(
            screen_center=self.screen_center,
            segment=self.segment,
            image_size=self.image_size,
            board_bounds=self.board_bounds,
            grid_size=self.grid_size,
            position_verified=False,
        )
        self.assertIsInstance(result, dict)
        self.assertIn("direction", result)
        self.assertIn("first_board_cell", result)
        self.assertIn("segment", result)
        self.assertEqual(result["segment"], self.segment)
        self.assertFalse(result.get("game_taps_enabled", True))
        # No live-game or firing verification is claimed by this geometry helper
        self.assertNotIn("actual_firing_verified", result)
        self.assertNotIn("gameplay_access_enabled", result)
        self.assertFalse(result.get("verified_screen_position", True))
        # Direction is a candidate only; not a verified live-game claim
        self.assertIn(result["direction"], ("up", "down", "left", "right"))

        # Source inputs not mutated
        self.assertEqual(self.screen_center, self.original_center)
        self.assertEqual(self.image_size, self.original_size)
        self.assertEqual(self.board_bounds, self.original_bounds)
        self.assertEqual(self.grid_size, self.original_grid)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        # Occupancy is provisional; no verification claimed

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any evaluation."""
        valid_center = (540, 1110)
        valid_size = (1080, 2220)

        with self.assertRaises(TypeError):
            calculate_firing_geometry(valid_center, 123, valid_size)

        with self.assertRaises(TypeError):
            calculate_firing_geometry("not-a-pair", "bottom", valid_size)

        with self.assertRaises(TypeError):
            calculate_firing_geometry(valid_center, "bottom", (1080,))

        with self.assertRaises(TypeError):
            calculate_firing_geometry(valid_center, "bottom", valid_size, board_bounds=(1, 2, 3))

        with self.assertRaises(TypeError):
            calculate_firing_geometry((540, True), "bottom", valid_size)

        with self.assertRaises(ValueError):
            calculate_firing_geometry(valid_center, "diagonal", valid_size)

        with self.assertRaises(ValueError):
            calculate_firing_geometry(valid_center, "bottom", (0, 2220))

        with self.assertRaises(ValueError):
            calculate_firing_geometry(valid_center, "bottom", valid_size, grid_size=(0, 35))


if __name__ == "__main__":
    unittest.main()
