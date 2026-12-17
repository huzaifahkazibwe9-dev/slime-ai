#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining observation_pipeline
.evaluate_observations to readiness_coordinator.assess and occupancy_mask.
build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms observation evaluation remains advisory (transition_verified,
tile_removals_verified and game_taps_enabled remain false), readiness
assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready
false, diagnostic_ready true), occupancy provisional (verified=False), inputs
not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/
ValueError on malformed inputs.
"""

import copy
import unittest

from game_state import GameState, Shooter
from observation_pipeline import evaluate_observations
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_observation(size=35, colour="cyan"):
    """Minimal valid observation dict with a rectangular colour board."""
    board = [[colour] * size for _ in range(size)]
    board[0][0] = "red"
    return {
        "image_size": [size * 10, size * 10],
        "grid_size": [size, size],
        "bounds": [0, 0, size * 10, size * 10],
        "board": board,
    }


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-obs-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class ObservationReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.previous = _make_synthetic_observation()
        self.current = _make_synthetic_observation(colour="blue")
        self.original_previous_board = copy.deepcopy(self.previous["board"])
        self.original_current_board = copy.deepcopy(self.current["board"])
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_observation_readiness_occupancy_advisory_chain(self):
        """Chain observation evaluation to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms observation report remains advisory (transition_verified,
        tile_removals_verified and game_taps_enabled false), readiness remains
        diagnostic-only (game_taps_enabled and autonomous_play_ready false,
        diagnostic_ready true), occupancy provisional (verified=False), inputs
        not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
        TypeError/ValueError on malformed inputs.
        """
        # 1. Observation evaluation (advisory; never claims transition or tile removal)
        report = evaluate_observations(self.previous, self.current)
        self.assertIsInstance(report, dict)
        self.assertIn(
            report["status"],
            (
                "NO_BOARD_CHANGE",
                "EDGE_CHANGE_NEEDS_REVIEW",
                "INTERIOR_CHANGE_NEEDS_REVIEW",
                "REJECTED_SUSPICIOUS_EDGE_CHANGE",
            ),
        )
        self.assertFalse(report["transition_verified"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(self.previous["board"], self.original_previous_board)
        self.assertEqual(self.current["board"], self.original_current_board)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "observation_advisory": True,
            "status": report["status"],
            "transition_verified": report["transition_verified"],
            "tile_removals_verified": report["tile_removals_verified"],
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_state_board)

        # 3. Occupancy mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            evaluate_observations(None, self.current)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_observations(self.previous, "not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})  # bad state
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, None, {}, {}, {})  # bad audit
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
