#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining color_components.find_components
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
component detection remains advisory (no verified/gameplay flags claimed on
components), readiness diagnostic-only, occupancy provisional, inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from color_components import find_components
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225.
    All cells are non-empty strings (find_components rejects None).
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
        id="synth-color-components-1",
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


class ColorComponentsReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", "cyan"],
            ["cyan", "blue", "blue"],
            ["green", "green", "red"],
        ]
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain component detection -> readiness -> occupancy on pure synthetic data."""
        # 1. Component detection remains advisory
        components = find_components(self.board)
        self.assertIsInstance(components, dict)
        self.assertIn("red", components)
        self.assertIn("blue", components)
        self.assertIn("green", components)
        # No verification or gameplay flags on any component
        for colour, comps in components.items():
            self.assertIsInstance(comps, list)
            for comp in comps:
                self.assertNotIn("verified", comp)
                self.assertNotIn("gameplay_verified", comp)
                self.assertNotIn("game_taps_enabled", comp)
                self.assertIsInstance(comp.get("size"), int)
                self.assertGreater(comp["size"], 0)

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)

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
            find_components(None)
        with self.assertRaises((TypeError, ValueError)):
            find_components("not a list")
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red"], "not-a-list"])
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red", "blue"], ["cyan"]])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red", None]])  # None not allowed
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red", ""]])  # empty string
        with self.assertRaises((TypeError, ValueError)):
            find_components([["red", "   "]])  # whitespace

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
