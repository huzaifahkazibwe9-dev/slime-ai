#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for resource_manager.

Uses only in-memory synthetic data. Does not enable gameplay taps
and does not depend on private Level 39 fixtures.
"""

import copy
import unittest

from resource_manager import Mode, ResourceManager
from occupancy_mask import build_occupancy_mask
import main


class ResourceManagerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.manager = ResourceManager()
        self.occupancy_board = [["red", None], [None, "blue"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_resource_manager_advisory_chain(self):
        """Extend synthetic offline pipeline with ResourceManager chained to
        occupancy_mask on pure in-memory synthetic data.
        Confirms advisory status with game_taps_enabled remaining False,
        PLAY mode blocked, no gameplay flags claimed, inputs not mutated,
        occupancy provisional.
        No private fixtures. Offline/advisory only.
        """
        # Starts safe
        status = self.manager.status()
        self.assertEqual(status["mode"], "IDLE")
        self.assertFalse(status["game_taps_enabled"])
        self.assertFalse(status["background_loop"])
        self.assertFalse(status["timer_running"])
        self.assertFalse(self.manager.game_taps_enabled)

        # ANALYSE is advisory-only
        status = self.manager.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertTrue(self.manager.can_process("ANALYSE"))
        self.assertFalse(self.manager.can_process("PLAY"))
        self.assertFalse(status["game_taps_enabled"])

        # PLAY remains blocked
        with self.assertRaises(PermissionError):
            self.manager.set_mode("PLAY")
        self.assertEqual(self.manager.mode, Mode.ANALYSE)
        self.assertFalse(self.manager.game_taps_enabled)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(self.manager.game_taps_enabled)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed mode/task inputs.
        """
        with self.assertRaises(TypeError):
            self.manager.set_mode(None)
        with self.assertRaises(TypeError):
            self.manager.set_mode(42)
        with self.assertRaises(TypeError):
            self.manager.set_mode(True)

        with self.assertRaises(ValueError):
            self.manager.set_mode("INVALID_MODE")

        self.manager.set_mode("ANALYSE")
        with self.assertRaises(TypeError):
            self.manager.can_process(None)
        with self.assertRaises(TypeError):
            self.manager.can_process(1)
        with self.assertRaises(TypeError):
            self.manager.can_process({})

        # Safety still holds after rejections
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(self.manager.game_taps_enabled)
        self.assertEqual(self.manager.mode, Mode.ANALYSE)


if __name__ == "__main__":
    unittest.main()
