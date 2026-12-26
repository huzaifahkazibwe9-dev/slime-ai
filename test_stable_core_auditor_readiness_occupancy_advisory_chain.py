#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for stable_core_auditor.audit_pair.

Chains pure in-memory synthetic numpy arrays to readiness_coordinator.assess and
occupancy_mask.build_occupancy_mask. Confirms stable-core audit remains advisory
(no planning_authorized, game_taps_enabled, or stable_core_verified claimed),
readiness diagnostic-only, occupancy provisional, source arrays not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
No private fixtures, screenshots, or device interaction.
"""

import copy
import unittest

import numpy as np

from stable_core_auditor import audit_pair, sha256
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_images(h=1200, w=1000):
    """Minimal RGB arrays large enough for BOARD crop (201, 431, 881, 1113)."""
    a = np.zeros((h, w, 3), dtype=np.int16)
    b = a.copy()
    return a, b


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-stable-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_synthetic_board(size=35):
    return [["cyan"] * size for _ in range(size)]


class StableCoreAuditorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.img_a, self.img_b = _make_synthetic_images()
        self.original_a = self.img_a.copy()
        self.original_b = self.img_b.copy()
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = _make_synthetic_board()
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_synthetic_stable_core_audit_remains_advisory_and_chains_safely(self):
        """Chain audit_pair -> readiness.assess -> occupancy; confirm advisory only."""
        result = audit_pair(self.img_a, self.img_b)
        self.assertEqual(result["core_changed_cells"], 0)
        self.assertEqual(result["core_mean_rgb_difference"], 0.0)
        self.assertIn("core_cells_checked", result)
        self.assertGreater(result["core_cells_checked"], 0)
        # Advisory: pure function does not authorize planning or taps
        self.assertFalse(result.get("planning_authorized", False))
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertNotIn("stable_core_verified", result)

        # Source arrays not mutated
        self.assertTrue(np.array_equal(self.img_a, self.original_a))
        self.assertTrue(np.array_equal(self.img_b, self.original_b))

        # Chain to readiness on independent synthetic state (diagnostic only)
        firing = {
            "stable_core_advisory": True,
            "core_changed_cells": result["core_changed_cells"],
            "core_mean_rgb_difference": result["core_mean_rgb_difference"],
        }
        readiness = assess(self.state, {}, {}, {}, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready"))
        self.assertFalse(readiness.get("game_taps_enabled"))
        self.assertFalse(readiness.get("autonomous_play_ready"))
        self.assertIn(
            "live_execution_path_implemented",
            readiness.get("live_execution_blockers", []),
        )
        self.assertEqual(self.state.board, self.original_state_board)

        # Chain to occupancy_mask on independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_changed_core_still_advisory_and_chains(self):
        """Mutated synthetic images produce non-zero change counts but stay advisory."""
        img_b_mut = self.img_b.copy()
        # Mutate inside board crop core region
        img_b_mut[500:520, 400:420] = 80
        result = audit_pair(self.img_a, img_b_mut)
        self.assertGreater(result["core_changed_cells"], 0)
        self.assertFalse(result.get("planning_authorized", False))
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))

        readiness = assess(self.state, {}, {}, {}, {"stable_core_changed": True})
        self.assertTrue(readiness.get("diagnostic_ready"))
        self.assertFalse(readiness.get("game_taps_enabled"))
        self.assertFalse(readiness.get("autonomous_play_ready"))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError, AttributeError)):
            audit_pair(None, self.img_b)
        with self.assertRaises((TypeError, ValueError, AttributeError)):
            audit_pair(self.img_a, None)
        with self.assertRaises((TypeError, ValueError, AttributeError)):
            audit_pair("not-an-array", self.img_b)
        with self.assertRaises(TypeError):
            sha256(None)
        with self.assertRaises(TypeError):
            sha256(42)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        # State board must remain intact after fail-closed attempts
        self.assertEqual(self.state.board, self.original_state_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
