#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression: conveyor geometry to firing evaluation.

Chains calculate_firing_geometry to firing_adapter.evaluate_lane_target (and
firing_evaluator.trace_firing_path) on pure in-memory synthetic data.
Confirms advisory/structural outputs only, inputs not mutated, occupancy
provisional, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.

No private fixtures. Offline/advisory only. No gameplay taps.
"""

import copy
import unittest

from conveyor_geometry import calculate_firing_geometry
from firing_adapter import evaluate_lane_target
from firing_evaluator import trace_firing_path
from game_state import GameState
from occupancy_mask import build_occupancy_mask
import main


class GeometryToFiringAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        # Small synthetic geometry inputs (not a real screenshot)
        self.screen_center = (200, 400)
        self.segment = "bottom"
        self.image_size = (400, 800)
        self.board_bounds = (50, 100, 350, 700)
        self.grid_size = (5, 5)
        self.original_center = copy.deepcopy(self.screen_center)
        self.original_size = copy.deepcopy(self.image_size)
        self.original_bounds = copy.deepcopy(self.board_bounds)
        self.original_grid = copy.deepcopy(self.grid_size)

        # Synthetic board for occupancy
        self.occupancy_board = [["cyan", None, "cyan"], [None, "white", None]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_geometry_to_firing_advisory_chain(self):
        """Chain geometry calculation to firing path evaluation on synthetic data.

        Confirms both remain advisory, safety flags stay false, source inputs
        not mutated, and a matching first cell is reported without claiming
        live-game verification.
        """
        geometry = calculate_firing_geometry(
            screen_center=self.screen_center,
            segment=self.segment,
            image_size=self.image_size,
            board_bounds=self.board_bounds,
            grid_size=self.grid_size,
            position_verified=False,
        )
        self.assertIsInstance(geometry, dict)
        self.assertFalse(geometry.get("game_taps_enabled", True))
        self.assertFalse(geometry.get("verified_screen_position", True))
        self.assertIn(geometry["direction"], ("up", "down", "left", "right"))
        first_cell = geometry["first_board_cell"]
        self.assertIsInstance(first_cell, (tuple, list))
        self.assertEqual(len(first_cell), 2)

        # Build a synthetic GameState with a colour at the first board cell
        rows, cols = self.grid_size[1], self.grid_size[0]
        board = [[None] * cols for _ in range(rows)]
        x, y = first_cell
        if 0 <= y < rows and 0 <= x < cols:
            board[y][x] = "red"
        state = GameState(board)
        original_board = copy.deepcopy(board)

        # bottom segment produces "up" direction which maps to bottom_up
        simulator_direction = "bottom_up" if geometry["direction"] == "up" else "top_down"
        lane = x if geometry["direction"] in ("up", "down") else y

        result = evaluate_lane_target(state, simulator_direction, lane, "red")
        self.assertIsInstance(result, dict)
        # Adapter does not claim gameplay verification or taps (explicit False)
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("live_execution_allowed", False))
        self.assertEqual(result.get("status"), "MATCH")
        self.assertEqual(result.get("cell"), first_cell)
        # Inputs not mutated
        self.assertEqual(self.screen_center, self.original_center)
        self.assertEqual(self.image_size, self.original_size)
        self.assertEqual(self.board_bounds, self.original_bounds)
        self.assertEqual(self.grid_size, self.original_grid)
        self.assertEqual(board, original_board)

        # Direct trace for additional confirmation
        trace = trace_firing_path(state, first_cell, geometry["direction"])
        self.assertIsInstance(trace, dict)
        self.assertFalse(trace.get("game_taps_enabled", False))
        self.assertFalse(trace.get("gameplay_verified", False))
        self.assertTrue(trace.get("found"))

        # Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_geometry_and_firing_inputs(self):
        """Fail-closed TypeError/ValueError before any evaluation or side effects."""
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry(None, "bottom", (400, 800))
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry((200, 400), "unknown", (400, 800))
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry((200, 400), "bottom", (-1, 800))

        # Firing path rejects bad state / direction
        bad_state = GameState([["red", None], [None, "blue"]])
        with self.assertRaises((TypeError, ValueError)):
            trace_firing_path(bad_state, (0, 0), "diagonal")
        with self.assertRaises((TypeError, ValueError)):
            trace_firing_path("not-a-state", (0, 0), "up")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_lane_target(bad_state, "invalid", 0, "red")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_lane_target(bad_state, "top_down", -1, "red")


if __name__ == "__main__":
    unittest.main()
