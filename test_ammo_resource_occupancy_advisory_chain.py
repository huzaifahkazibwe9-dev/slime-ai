#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining ammo_reconciliation,
resource_manager mode control, and occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from ammo_reconciliation import reconcile_simulated_ammo
from resource_manager import ResourceManager
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board():
    """Minimal structural board for occupancy after ammo and resource advisory."""
    return [
        ["cyan", None],
        [None, "white"],
    ]


class AmmoResourceOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.rm = ResourceManager()
        self.original_mode = self.rm.mode

    def test_synthetic_ammo_resource_occupancy_advisory_chain(self):
        """Chain ammo conservation advisory to resource mode control to occupancy.

        Confirms ammo status is advisory only, PLAY mode remains blocked,
        occupancy provisional (verified=False), inputs not mutated,
        GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError/
        PermissionError on malformed or disallowed inputs.
        """
        # Ammo advisory
        recon = reconcile_simulated_ammo(initial_ammo=8, shots_used=3, reported_remaining=5)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")
        self.assertFalse(recon.get("gameplay_verified", False))

        # Resource mode stays safe
        status = self.rm.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertFalse(self.rm.game_taps_enabled)
        self.assertFalse(self.rm.can_process("PLAY"))

        # Attempt PLAY is blocked
        with self.assertRaises(PermissionError):
            self.rm.set_mode("PLAY")

        # Chain to occupancy
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Fail-closed on malformed inputs that raise
        with self.assertRaises((TypeError, ValueError)):
            self.rm.set_mode(123)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Ammo invalid counts are advisory (do not raise)
        bad = reconcile_simulated_ammo("8", 1, 7)
        self.assertFalse(bad["consistent"])
        self.assertEqual(bad["status"], "INVALID_AMMUNITION_COUNTS")

        # Resource can still pause/resume safely
        paused = self.rm.pause()
        self.assertEqual(paused["mode"], "PAUSED")
        resumed = self.rm.resume()
        self.assertEqual(resumed["mode"], "IDLE")


if __name__ == "__main__":
    unittest.main()
