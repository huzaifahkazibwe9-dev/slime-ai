#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining board_transition_auditor,
resource_manager mode control, and occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from board_transition_auditor import audit_transition
from resource_manager import ResourceManager
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=4, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]


class BoardTransitionResourceOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.before = _make_synthetic_board()
        self.after = _make_synthetic_board()
        # One valid removal
        self.after[0][0] = None
        self.original_before = copy.deepcopy(self.before)
        self.original_after = copy.deepcopy(self.after)
        self.rm = ResourceManager()

    def test_synthetic_board_transition_resource_occupancy_advisory_chain(self):
        """Chain transition audit to resource mode control to occupancy.

        Confirms transition report is advisory (valid with one removal, no gameplay
        flags claimed), PLAY mode remains blocked, occupancy provisional
        (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False,
        and fail-closed TypeError/ValueError/PermissionError on malformed or
        disallowed inputs.
        """
        # Transition advisory
        report = audit_transition(self.before, self.after)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["valid"])
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["removed"], 1)
        self.assertEqual(report["added"], 0)
        self.assertEqual(report["recoloured"], 0)
        # Explicit fail-closed safety flags
        self.assertIn("gameplay_verified", report)
        self.assertFalse(report["gameplay_verified"])
        self.assertIn("game_taps_enabled", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("board_transition_verified", report)
        self.assertFalse(report["board_transition_verified"])

        # Resource mode stays safe; PLAY remains blocked
        status = self.rm.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertFalse(self.rm.game_taps_enabled)
        self.assertFalse(self.rm.can_process("PLAY"))

        with self.assertRaises(PermissionError):
            self.rm.set_mode("PLAY")

        # Chain after-board to occupancy (provisional)
        occupancy = build_occupancy_mask(self.after)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 4)
        self.assertEqual(occupancy["height"], 4)

        # Inputs not mutated
        self.assertEqual(self.before, self.original_before)
        self.assertEqual(self.after, self.original_after)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Fail-closed on malformed inputs
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(None, self.after)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(self.before, "not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            self.rm.set_mode(123)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Resource can still pause/resume safely
        paused = self.rm.pause()
        self.assertEqual(paused["mode"], "PAUSED")
        resumed = self.rm.resume()
        self.assertEqual(resumed["mode"], "IDLE")


if __name__ == "__main__":
    unittest.main()
