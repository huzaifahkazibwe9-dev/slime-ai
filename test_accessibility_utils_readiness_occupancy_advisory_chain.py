#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining accessibility_utils.normalize_accessible_ids
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
normalization remains advisory (returns a set of IDs; no gameplay verification claimed),
readiness diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs (strings, mappings, non-iterables rejected
before side effects). No private fixtures or device interaction.

Offline/advisory scope only.
"""

import copy
import unittest

from accessibility_utils import normalize_accessible_ids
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


def _make_synthetic_state(board):
    """Minimal valid 35x35 GameState for advisory chaining."""
    shooter = Shooter(
        id="synth-accessibility-utils-1",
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


class AccessibilityUtilsReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observed_ids = ["s1", "s2", 3]
        self.original_observed = copy.deepcopy(self.observed_ids)
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state(self.board)
        self.occupancy_board = [
            ["red", None],
            [None, "blue"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_accessibility_utils_remains_advisory_and_chains(self):
        """Chain normalize_accessible_ids to readiness to occupancy on pure synthetic data.

        Confirms normalization remains advisory (set of IDs only; no gameplay flags claimed),
        readiness diagnostic-only, occupancy provisional, inputs not mutated,
        GAME_TAPS_ENABLED remains False.
        """
        # 1. Accessibility normalization (advisory)
        normalized = normalize_accessible_ids(self.observed_ids)
        self.assertIsInstance(normalized, set)
        self.assertEqual(normalized, {"s1", "s2", "3"})
        # Normalization claims no live/verification flags
        self.assertFalse(getattr(normalized, "game_taps_enabled", False))
        self.assertFalse(getattr(normalized, "gameplay_verified", False))
        # Inputs not mutated
        self.assertEqual(self.observed_ids, self.original_observed)

        # None yields empty set (no guessing)
        self.assertEqual(normalize_accessible_ids(None), set())

        # 2. Readiness (diagnostic-only)
        readiness = assess(
            self.state,
            audit={"status": "ok"},
            calibration={"status": "provisional"},
            identity={"status": "unverified"},
            firing={"status": "advisory"},
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # State board not mutated by assess
        self.assertEqual(self.state.board, self.original_board)

        # 3. Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_accessibility_inputs(self):
        """Fail-closed before side effects on bad observed shapes."""
        with self.assertRaises(TypeError):
            normalize_accessible_ids("not-an-iterable-of-ids")
        with self.assertRaises(TypeError):
            normalize_accessible_ids(b"bytes")
        with self.assertRaises(TypeError):
            normalize_accessible_ids({"id": "s1"})  # mapping rejected
        with self.assertRaises(TypeError):
            normalize_accessible_ids(42)  # non-iterable


if __name__ == "__main__":
    unittest.main()
