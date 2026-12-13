#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for resource_manager.ResourceManager.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from resource_manager import ResourceManager, Mode
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour] * size for _ in range(size)]


class ResourceManagerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.manager = ResourceManager()
        self.board = _make_synthetic_board()
        self.shooters = {
            "s1": Shooter(
                id="s1",
                color="cyan",
                ammo=2,
                direction="right",
                accessible=False,
                panel_center=(10, 10),
            ),
        }
        self.state = GameState(
            board=copy.deepcopy(self.board),
            shooters=copy.deepcopy(self.shooters),
        )
        self.original_board = copy.deepcopy(self.state.board)

    def test_synthetic_resource_manager_advisory_chain(self):
        """Extend synthetic offline pipeline with ResourceManager.set_mode /
        can_process chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory status (game_taps_enabled false, PLAY blocked),
        inputs not mutated, occupancy provisional (verified=False), and
        fail-closed TypeError/ValueError/PermissionError on invalid inputs.
        No private fixtures. Offline/advisory only.
        """
        # Starts advisory / safe
        status = self.manager.status()
        self.assertIsInstance(status, dict)
        self.assertEqual(status["mode"], "IDLE")
        self.assertFalse(status["game_taps_enabled"])
        self.assertFalse(self.manager.game_taps_enabled)
        self.assertFalse(status.get("background_loop", True))
        self.assertFalse(status.get("timer_running", True))

        # ANALYSE is advisory-only
        analyse_status = self.manager.set_mode("ANALYSE")
        self.assertEqual(analyse_status["mode"], "ANALYSE")
        self.assertTrue(self.manager.can_process("ANALYSE"))
        self.assertFalse(self.manager.can_process("PLAY"))
        self.assertFalse(analyse_status["game_taps_enabled"])

        # PLAY remains blocked
        with self.assertRaises(PermissionError):
            self.manager.set_mode("PLAY")
        self.assertNotEqual(self.manager.mode, Mode.PLAY)
        self.assertFalse(self.manager.game_taps_enabled)

        # Pause / resume stay advisory
        self.manager.pause()
        self.assertEqual(self.manager.mode, Mode.PAUSED)
        self.assertFalse(self.manager.can_process("ANALYSE"))
        resume_status = self.manager.resume()
        self.assertEqual(resume_status["mode"], "IDLE")
        self.assertFalse(resume_status["game_taps_enabled"])

        # Chain board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.state.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)

        # Inputs are never mutated
        self.assertEqual(self.state.board, self.original_board)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            self.manager.set_mode(123)
        with self.assertRaises(TypeError):
            self.manager.set_mode(None)
        with self.assertRaises(ValueError):
            self.manager.set_mode("INVALID_MODE")
        with self.assertRaises(TypeError):
            self.manager.can_process(123)
        with self.assertRaises(TypeError):
            self.manager.can_process(None)

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(self.manager.game_taps_enabled)
        self.assertFalse(occupancy.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
