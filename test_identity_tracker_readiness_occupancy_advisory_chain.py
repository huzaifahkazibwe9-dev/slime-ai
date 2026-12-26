#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining identity_tracker.validate_observations
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
identity validation remains advisory (returns error list only; no verified/gameplay
flags claimed, no side effects), readiness diagnostic-only, occupancy provisional,
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed
inputs. Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from identity_tracker import validate_observations
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225.
    All cells are non-empty strings.
    """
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
        id="synth-identity-1",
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


class IdentityTrackerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.shooters = {
            "s1": {"id": "s1", "color": "cyan"},
            "s2": {"id": "s2", "color": "red"},
        }
        self.positions = {
            "p1": {"id": "p1"},
            "p2": {"id": "p2"},
        }
        self.valid_observations = [
            {
                "frame_id": "synthetic-frame-1",
                "position_id": "p1",
                "shooter_id": "s1",
                "verified": True,
            }
        ]
        self.original_observations = copy.deepcopy(self.valid_observations)
        self.original_shooters = copy.deepcopy(self.shooters)
        self.original_positions = copy.deepcopy(self.positions)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain identity validation -> readiness -> occupancy on pure synthetic data."""
        # 1. Identity validation remains advisory (returns list of error strings only)
        errors = validate_observations(
            self.valid_observations, self.shooters, self.positions
        )
        self.assertIsInstance(errors, list)
        self.assertEqual(errors, [])  # valid with explicit verified=True

        # Unverified remains advisory (error reported, no gameplay claim)
        incomplete = copy.deepcopy(self.valid_observations)
        incomplete[0]["verified"] = False
        errors_bad = validate_observations(
            incomplete, self.shooters, self.positions
        )
        self.assertTrue(any("unverified identity" in e for e in errors_bad))

        # Inputs not mutated
        self.assertEqual(self.valid_observations, self.original_observations)
        self.assertEqual(self.shooters, self.original_shooters)
        self.assertEqual(self.positions, self.original_positions)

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
            validate_observations(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_observations("not a list")
        with self.assertRaises((TypeError, ValueError)):
            validate_observations(123)
        with self.assertRaises((TypeError, ValueError)):
            validate_observations(["not", "a", "dict"], shooters={}, positions={})
        with self.assertRaises((TypeError, ValueError)):
            validate_observations([], shooters="bad", positions={})
        with self.assertRaises((TypeError, ValueError)):
            validate_observations([], shooters={}, positions=42)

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
