#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining evidence_coordinator.audit_transition
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms the transition audit remains advisory, readiness assessment stays
diagnostic-only with all live flags false, occupancy is provisional, inputs
are not mutated, GAME_TAPS_ENABLED remains False, and fail-closed behaviour
on malformed inputs.
"""

import copy
import unittest

from evidence_coordinator import audit_transition
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_boards(size=6):
    """Minimal valid rectangular boards for transition audit (size >= 5 for edge width)."""
    previous = [["red" if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]
    current = copy.deepcopy(previous)
    # Single interior change
    current[3][3] = "blue"
    return previous, current


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-evidence-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class EvidenceTransitionReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.previous, self.current = _make_synthetic_boards()
        self.original_previous = copy.deepcopy(self.previous)
        self.original_current = copy.deepcopy(self.current)
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = [
            ["cyan", None, "cyan"],
            [None, "red", None],
            ["cyan", None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_evidence_transition_readiness_occupancy_advisory_chain(self):
        """Chain transition audit to readiness assessment to occupancy mask
        on pure in-memory synthetic data.

        Confirms transition report is advisory (verified flags false),
        readiness remains diagnostic-only (game_taps_enabled and
        autonomous_play_ready false), occupancy provisional (verified=False),
        inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
        TypeError/ValueError on malformed inputs.
        """
        # 1. Transition audit (advisory only)
        transition = audit_transition(self.previous, self.current)
        self.assertFalse(transition["transition_verified"])
        self.assertFalse(transition["tile_removals_verified"])
        self.assertFalse(transition["game_taps_enabled"])
        self.assertIn(transition["status"], (
            "UNCHANGED",
            "SUSPICIOUS_EDGE_ONLY_CHANGE",
            "INTERIOR_CHANGE_REQUIRES_REVIEW",
            "EDGE_CHANGE_REQUIRES_REVIEW",
        ))
        self.assertEqual(self.previous, self.original_previous)
        self.assertEqual(self.current, self.original_current)

        # 2. Feed transition result into readiness as the audit dict
        #    (still incomplete evidence → diagnostic only)
        audit = transition  # pure synthetic, no verification flags set to True
        calibration = {}
        identity = {}
        firing = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_state_board)

        # 3. Occupancy mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertIn("mask", occupancy)
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any mutation or side effects."""
        # Malformed boards to audit_transition
        with self.assertRaises((TypeError, ValueError)):
            audit_transition("not-a-board", self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(self.previous, None)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([[1, 2]], [[1, 2]])  # non-string cells

        # Malformed state to assess
        with self.assertRaises(TypeError):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, "not-a-dict", {}, {}, {})

        # Malformed board to occupancy
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Inputs still unchanged
        self.assertEqual(self.previous, self.original_previous)
        self.assertEqual(self.current, self.original_current)
        self.assertEqual(self.state.board, self.original_state_board)
        self.assertEqual(self.occupancy_board, self.original_occupancy)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
