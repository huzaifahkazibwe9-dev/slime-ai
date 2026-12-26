#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for firing_simulator.simulate.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from firing_simulator import simulate, validate_board
from occupancy_mask import build_occupancy_mask
import main


def _small_board(fill="cyan", size=5):
    """Minimal rectangular board for occupancy chaining (not a 35-row firing board)."""
    return [[fill] * size for _ in range(size)]


class FiringSimulatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [["cyan"] * 35 for _ in range(35)]
        # Place a non-matching cell to force a blocked status
        self.board[5][10] = "white"

    def test_synthetic_firing_simulator_advisory_chain(self):
        """Extend synthetic offline pipeline with firing_simulator.simulate
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (private copy, no live flags), original board
        unchanged, occupancy provisional (verified=False), and fail-closed
        TypeError/ValueError on invalid inputs. No private fixtures. Offline/advisory only.
        """
        original = copy.deepcopy(self.board)

        result = simulate(self.board, "top_down", 10, "cyan", 8)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["status"], "BLOCKED_BY_DIFFERENT_COLOUR")
        self.assertGreater(result["shots_used"], 0)
        self.assertLess(result["shots_used"], 8)
        self.assertIn("simulated_board", result)
        # Original board is never mutated
        self.assertEqual(self.board, original)
        # Simulated board is a private copy that did change
        self.assertIsNot(result["simulated_board"], self.board)
        self.assertIsNone(result["simulated_board"][0][10])

        # Chain the (modified) simulated board to occupancy_mask
        occupancy = build_occupancy_mask(result["simulated_board"])
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)

        # Also exercise a small pure synthetic board through occupancy for the advisory path
        small = _small_board("red")
        small_occ = build_occupancy_mask(small)
        self.assertFalse(small_occ["verified"])

        # Fail-closed checks
        with self.assertRaises(TypeError):
            simulate("not-a-board", "top_down", 0, "cyan", 1)
        with self.assertRaises(TypeError):
            simulate(None, "top_down", 0, "cyan", 1)
        with self.assertRaises(TypeError):
            simulate(self.board, None, 0, "cyan", 1)
        with self.assertRaises(ValueError):
            simulate(self.board, "diagonal", 0, "cyan", 1)
        with self.assertRaises(TypeError):
            simulate(self.board, "top_down", True, "cyan", 1)  # bool is not int
        with self.assertRaises(ValueError):
            simulate(self.board, "top_down", 40, "cyan", 1)
        with self.assertRaises(TypeError):
            simulate(self.board, "top_down", 0, "cyan", "many")
        with self.assertRaises(ValueError):
            simulate(self.board, "top_down", 0, "cyan", -1)
        with self.assertRaises(TypeError):
            simulate(self.board, "top_down", 0, None, 1)
        with self.assertRaises(ValueError):
            simulate(self.board, "top_down", 0, "", 1)

        # validate_board fail-closed
        with self.assertRaises(TypeError):
            validate_board("bad")
        with self.assertRaises(ValueError):
            validate_board([["cyan"] * 34])  # wrong width

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("live_execution_allowed", False))


if __name__ == "__main__":
    unittest.main()
