#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for board_transition_auditor.audit_transition.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from board_transition_auditor import audit_transition
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=35, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour] * size for _ in range(size)]


class BoardTransitionAuditorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.before = _make_synthetic_board()
        self.after = _make_synthetic_board()
        # One removal for a valid transition
        self.after[0][0] = None
        self.original_before = copy.deepcopy(self.before)
        self.original_after = copy.deepcopy(self.after)

    def test_synthetic_audit_transition_advisory_chain(self):
        """Extend synthetic offline pipeline with board_transition_auditor.audit_transition
        chained to occupancy_mask on pure in-memory synthetic boards.
        Confirms advisory report (valid transition with one removal; no gameplay
        flags claimed), inputs not mutated, occupancy provisional (verified=False),
        and fail-closed TypeError/ValueError on invalid inputs. No private fixtures.
        Offline/advisory only.
        """
        report = audit_transition(self.before, self.after)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["valid"])
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["rows"], 35)
        self.assertEqual(report["columns"], 35)
        self.assertEqual(report["removed"], 1)
        self.assertEqual(report["unchanged"], 35 * 35 - 1)
        self.assertEqual(report["added"], 0)
        self.assertEqual(report["recoloured"], 0)
        self.assertEqual(report["before_occupied"], 35 * 35)
        self.assertEqual(report["after_occupied"], 35 * 35 - 1)

        # Explicit fail-closed: no gameplay verification claimed
        self.assertIn("gameplay_verified", report)
        self.assertFalse(report["gameplay_verified"])
        self.assertIn("game_taps_enabled", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("board_transition_verified", report)
        self.assertFalse(report["board_transition_verified"])
        self.assertNotIn("planning_authorized", report)

        # Inputs are never mutated
        self.assertEqual(self.before, self.original_before)
        self.assertEqual(self.after, self.original_after)

        # Chain after-board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.after)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)
        # One empty cell, rest cyan background → foreground_total still 0
        self.assertEqual(occupancy["foreground_total"], 0)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            audit_transition(None, self.after)
        with self.assertRaises(TypeError):
            audit_transition(self.before, "not-a-board")
        with self.assertRaises(TypeError):
            audit_transition([[1]], [[None]])  # non-string cell
        with self.assertRaises(ValueError):
            audit_transition([], [])
        with self.assertRaises(ValueError):
            audit_transition([[]], [[]])
        with self.assertRaises(ValueError):
            audit_transition([["a", "b"]], [["a"]])  # ragged
        with self.assertRaises(ValueError):
            audit_transition([[""]], [[None]])
        with self.assertRaises(ValueError):
            audit_transition([["   "]], [["white"]])

        # Invalid transition (recolour) is reported, not raised
        bad = audit_transition([["cyan"]], [["blue"]])
        self.assertFalse(bad["valid"])
        self.assertIn("Existing tiles changed colour", bad["errors"])

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(occupancy.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
