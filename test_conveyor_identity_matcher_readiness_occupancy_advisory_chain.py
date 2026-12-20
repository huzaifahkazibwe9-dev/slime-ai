#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for conveyor_identity_matcher validators.

Chains pure in-memory synthetic data through validate_visual_observations /
validate_visual_provenance to readiness_coordinator.assess and
occupancy_mask.build_occupancy_mask. Confirms identity matching remains
advisory (no identity_verified or gameplay verification claimed), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs. No private fixtures or
device interaction.
"""

import copy
import unittest

from conveyor_identity_matcher import (
    validate_visual_observations,
    validate_visual_provenance,
)
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


EXPECTED = [
    "bottom_1", "bottom_2", "right_1", "right_2",
    "top_1", "top_2", "left_1", "left_2",
]


def _make_synthetic_observations():
    """Minimal valid synthetic observations."""
    return [
        {"position_id": position, "colour": "white", "ammo": 10}
        for position in EXPECTED
    ]


def _make_synthetic_visual():
    """Minimal valid synthetic visual provenance."""
    return {
        "board_snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "session-001",
        "captured_at": "2026-11-23T10:00:00+03:00",
        "timestamp_identified": True,
    }


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-id-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_synthetic_board(size=35):
    return [["cyan"] * size for _ in range(size)]


class ConveyorIdentityMatcherReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observations = _make_synthetic_observations()
        self.original_observations = copy.deepcopy(self.observations)
        self.visual = _make_synthetic_visual()
        self.original_visual = copy.deepcopy(self.visual)
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = _make_synthetic_board()
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_synthetic_identity_matching_remains_advisory_and_chains_safely(self):
        """Chain validators -> readiness.assess -> occupancy; confirm advisory only."""
        errors = validate_visual_observations(self.observations, EXPECTED)
        self.assertEqual(errors, [])

        provenance_errors = validate_visual_provenance(self.visual)
        self.assertEqual(provenance_errors, [])

        # No verified flags claimed by the validators (they return error lists only)
        self.assertIsInstance(errors, list)
        self.assertIsInstance(provenance_errors, list)

        # Chain to readiness on independent synthetic state (diagnostic only)
        firing = {
            "identity_advisory": True,
            "observation_errors": len(errors),
            "provenance_errors": len(provenance_errors),
        }
        readiness = assess(self.state, {}, {}, {}, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready"))
        self.assertFalse(readiness.get("game_taps_enabled"))
        self.assertFalse(readiness.get("autonomous_play_ready"))
        self.assertIn("live_execution_path_implemented", readiness.get("live_execution_blockers", []))
        self.assertEqual(self.state.board, self.original_state_board)

        # Chain to occupancy_mask on independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Inputs not mutated
        self.assertEqual(self.observations, self.original_observations)
        self.assertEqual(self.visual, self.original_visual)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_observations(None, EXPECTED)
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_observations(self.observations, None)
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_provenance(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_provenance("not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
