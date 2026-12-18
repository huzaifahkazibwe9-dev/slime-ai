#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining observation_pipeline.evaluate_observations
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
observation evaluation remains advisory (game_taps_enabled, transition_verified
and tile_removals_verified remain false, no gameplay verification claimed),
readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from observation_pipeline import evaluate_observations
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


def _make_synthetic_observation(size=35, colour="cyan"):
    """Minimal valid observation dict with a rectangular colour board."""
    board = _make_synthetic_board(size)
    # Override a few cells if colour differs, but keep structure
    if colour != "cyan":
        for r in range(size):
            for c in range(size):
                if board[r][c] == "cyan":
                    board[r][c] = colour
    return {
        "image_size": [size * 10, size * 10],
        "grid_size": [size, size],
        "bounds": [0, 0, size * 10, size * 10],
        "board": board,
    }


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-observation-pipeline-1",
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


class ObservationPipelineReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.previous = _make_synthetic_observation()
        self.current = _make_synthetic_observation()
        self.original_previous = copy.deepcopy(self.previous)
        self.original_current = copy.deepcopy(self.current)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain observation evaluation -> readiness -> occupancy on pure synthetic data."""
        # 1. Observation evaluation remains advisory
        result = evaluate_observations(self.previous, self.current)
        self.assertIsInstance(result, dict)
        self.assertIn(result["status"], ("NO_BOARD_CHANGE", "EDGE_CHANGE_NEEDS_REVIEW", "INTERIOR_CHANGE_NEEDS_REVIEW", "REJECTED_INCOMPATIBLE_OBSERVATIONS"))
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("live_execution_allowed", False))
        self.assertIsInstance(result["changed_cells"], int)
        self.assertEqual(result["errors"], [])

        # Inputs not mutated
        self.assertEqual(self.previous, self.original_previous)
        self.assertEqual(self.current, self.original_current)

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
            evaluate_observations(None, self.current)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_observations("not-a-dict", self.current)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_observations(self.previous, None)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_observations(self.previous, 123)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_observations([], self.current)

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
