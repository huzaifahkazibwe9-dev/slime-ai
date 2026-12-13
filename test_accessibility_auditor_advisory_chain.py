#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for accessibility_auditor.audit_accessibility.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from accessibility_auditor import audit_accessibility
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour] * size for _ in range(size)]


class AccessibilityAuditorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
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
        self.original_shooters = {sid: copy.deepcopy(s) for sid, s in self.state.shooters.items()}

    def test_synthetic_audit_accessibility_advisory_chain(self):
        """Extend synthetic offline pipeline with accessibility_auditor.audit_accessibility
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report (eligible_groups count, all safety flags false,
        source_state_unchanged True), inputs not mutated, occupancy provisional
        (verified=False), and fail-closed TypeError on invalid inputs.
        No private fixtures. Offline/advisory only.
        """
        report = audit_accessibility(self.state)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["engine"], "build11ag_accessibility_auditor")
        self.assertGreaterEqual(report["groups_checked"], 1)
        self.assertEqual(report["eligible_groups"], 0)  # no verified tappable observation
        self.assertTrue(report["source_state_unchanged"])
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])

        # No gameplay verification claimed beyond the explicit false flags
        for result in report["results"]:
            self.assertFalse(result["game_taps_enabled"])
            self.assertIn("NO_VERIFIED_TAPPABILITY_OBSERVATION", result["reasons"])

        # Inputs are never mutated
        self.assertEqual(self.state.board, self.original_board)
        for sid, shooter in self.state.shooters.items():
            orig = self.original_shooters[sid]
            self.assertEqual(shooter.id, orig.id)
            self.assertEqual(shooter.color, orig.color)
            self.assertEqual(shooter.ammo, orig.ammo)
            self.assertEqual(shooter.accessible, orig.accessible)

        # Chain board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.state.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            audit_accessibility("not-a-state")
        with self.assertRaises(TypeError):
            audit_accessibility(None)
        with self.assertRaises(TypeError):
            audit_accessibility(self.state, observations="not-a-dict")
        with self.assertRaises(TypeError):
            audit_accessibility(self.state, observations=[])

        # With explicit observation still advisory
        obs_report = audit_accessibility(self.state, observations={"s1": {"tappable": True}})
        self.assertFalse(obs_report["game_taps_enabled"])
        self.assertFalse(obs_report["evidence_verified"])

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(occupancy.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
