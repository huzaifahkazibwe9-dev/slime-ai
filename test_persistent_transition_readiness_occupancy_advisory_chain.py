#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining persistent_transition.persistent_transition
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
persistent transition remains advisory (tile_removals_verified, board_transition_verified
and game_taps_enabled remain False; persistent changes are candidates only), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED remains
False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from persistent_transition import persistent_transition
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_obs(board_rgb=None, size=3):
    """Minimal observation dict for offline advisory testing."""
    if board_rgb is None:
        board_rgb = [[[255, 255, 255] for _ in range(size)] for _ in range(size)]
    return {
        "image_size": [100, 100],
        "grid_size": [size, size],
        "bounds": [0, 0, 100, 100],
        "raw_rgb": board_rgb,
    }


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[1][1] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-pt-1",
        color="red",
        ammo=3,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class PersistentTransitionReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.obs_a = _make_synthetic_obs()
        self.obs_b = copy.deepcopy(self.obs_a)
        self.obs_c = copy.deepcopy(self.obs_a)
        # Persistent interior change for the happy path
        self.obs_b["raw_rgb"][1][1] = [100, 100, 100]
        self.obs_c["raw_rgb"][1][1] = [101, 100, 100]
        self.original_a = copy.deepcopy(self.obs_a)
        self.original_b = copy.deepcopy(self.obs_b)
        self.original_c = copy.deepcopy(self.obs_c)

        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)

        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain persistent_transition -> readiness.assess -> occupancy."""
        # 1. Persistent transition remains advisory
        result = persistent_transition(self.obs_a, self.obs_b, self.obs_c)
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertGreaterEqual(result.get("persistent_changes", 0), 0)
        self.assertFalse(result.get("tile_removals_verified", True))
        self.assertFalse(result.get("board_transition_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertTrue(result.get("persistent_changes_are_candidates_only", False))

        # 2. Chain to diagnostic-only readiness
        audit = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "shooter_capture_provenance_verified": False,
        }
        readiness = assess(self.state, audit, {}, {}, {})
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(readiness.get("game_taps_enabled", False))
        self.assertFalse(readiness.get("gameplay_verified", False))
        self.assertFalse(readiness.get("live_execution_allowed", False))

        # 3. Occupancy mask remains provisional
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.obs_a, self.original_a)
        self.assertEqual(self.obs_b, self.original_b)
        self.assertEqual(self.obs_c, self.original_c)
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            {sid: (s.ammo, s.color, list(s.bonded_ids))
             for sid, s in self.state.shooters.items()},
            {sid: (s.ammo, s.color, list(s.bonded_ids))
             for sid, s in self.original_state.shooters.items()},
        )
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Malformed persistent_transition / assess / occupancy inputs fail closed."""
        valid = self.obs_a
        with self.assertRaises(TypeError):
            persistent_transition("not-dict", valid, valid)
        with self.assertRaises(TypeError):
            persistent_transition(valid, None, valid)
        with self.assertRaises(TypeError):
            persistent_transition(valid, valid, 123)

        with self.assertRaises(TypeError):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, "not-dict", {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, "not-dict", {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, {}, "not-dict", {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, {}, {}, "not-dict")

        with self.assertRaises(TypeError):
            build_occupancy_mask("not-a-board")
        with self.assertRaises(ValueError):
            build_occupancy_mask([])

        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
