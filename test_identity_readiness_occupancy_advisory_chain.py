#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining identity_tracker.validate_observations
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms identity observation validation remains advisory (returns error list;
empty only with explicit verified=True and known ids; never claims gameplay
verification), readiness assessment stays diagnostic-only (game_taps_enabled
and autonomous_play_ready false, diagnostic_ready true), occupancy provisional
(verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed inputs.
"""

import copy
import unittest

from identity_tracker import validate_observations
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour] * size for _ in range(size)]


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-identity-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class IdentityReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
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
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = _make_synthetic_board()
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_identity_readiness_occupancy_advisory_chain(self):
        """Chain identity observation validation to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms validation remains advisory (error list only; no gameplay
        verification claimed), readiness diagnostic-only, occupancy provisional,
        inputs not mutated, and GAME_TAPS_ENABLED stays False.
        """
        # 1. Validate observations (advisory error list)
        errors = validate_observations(
            self.valid_observations, self.shooters, self.positions
        )
        self.assertEqual(errors, [])
        # No gameplay verification claimed (returns plain list)
        self.assertIsInstance(errors, list)

        # Inputs are never mutated
        self.assertEqual(self.valid_observations, self.original_observations)
        self.assertEqual(self.shooters, self.original_shooters)
        self.assertEqual(self.positions, self.original_positions)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "identity_advisory": True,
            "observation_error_count": len(errors),
            "explicit_verified_present": True,
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration, identity, firing)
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
            validate_observations(None, self.shooters, self.positions)
        with self.assertRaises((TypeError, ValueError)):
            validate_observations("not-a-list", self.shooters, self.positions)
        with self.assertRaises((TypeError, ValueError)):
            validate_observations([{"frame_id": "f"}], "not-dict", self.positions)
        with self.assertRaises((TypeError, ValueError)):
            validate_observations([{"frame_id": "f"}], self.shooters, "not-dict")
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
