#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining evidence_coordinator.audit_transition
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
transition audit remains advisory (transition_verified, tile_removals_verified
and game_taps_enabled remain False), readiness diagnostic-only, occupancy
provisional, inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from evidence_coordinator import audit_transition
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
        id="synth-evidence-1",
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


class EvidenceCoordinatorAuditTransitionReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.previous = _make_synthetic_board()
        self.current = copy.deepcopy(self.previous)
        # Introduce a single interior change for a non-trivial audit
        self.current[10][10] = "green"
        self.original_previous = copy.deepcopy(self.previous)
        self.original_current = copy.deepcopy(self.current)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain transition audit -> readiness -> occupancy on pure synthetic data."""
        # 1. Transition audit remains advisory
        result = audit_transition(self.previous, self.current)
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertFalse(result.get("transition_verified", True))
        self.assertFalse(result.get("tile_removals_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertIn("changed_cells", result)
        self.assertGreaterEqual(result["changed_cells"], 1)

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
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertIn("mask", occupancy)

        # Occupancy input not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)
        self.assertEqual(self.state.board, self.original_state.board)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail closed before side effects on bad inputs."""
        with self.assertRaises(TypeError):
            audit_transition(None, self.current)
        with self.assertRaises(TypeError):
            audit_transition(self.previous, None)
        with self.assertRaises(ValueError):
            audit_transition([], self.current)
        with self.assertRaises(ValueError):
            # Dimension mismatch
            audit_transition(self.previous, self.previous[:10])
        with self.assertRaises(TypeError):
            assess(None, {}, {}, {}, {})
        with self.assertRaises(TypeError):
            build_occupancy_mask(None)
        with self.assertRaises(ValueError):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
