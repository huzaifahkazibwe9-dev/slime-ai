#!/usr/bin/env python3
"""Unit tests for accessibility_auditor.audit_accessibility_report.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, and no mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from accessibility_auditor import audit_accessibility_report
from game_state import GameState, Shooter


def _make_state(shooters=None, board=None):
    if board is None:
        board = [[None, None], [None, None]]
    if shooters is None:
        shooters = {
            "s1": Shooter(
                id="s1",
                color="red",
                ammo=5,
                panel_center=(10, 10),
                accessible=True,
            )
        }
    return GameState(board=board, shooters=shooters)


class AccessibilityAuditorReportTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_state()

    def test_valid_report(self):
        report = audit_accessibility_report(self.state)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["engine"], "build11ag_accessibility_auditor")
        self.assertGreaterEqual(report["result"]["groups_checked"], 1)
        self.assertFalse(report["result"]["evidence_verified"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_report(self):
        report = audit_accessibility_report("not a GameState")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Expected a GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_observations_type_error_report(self):
        report = audit_accessibility_report(self.state, observations="not a dict")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a dict", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_no_mutation(self):
        state_copy = copy.deepcopy(self.state)
        audit_accessibility_report(self.state)
        self.assertEqual(self.state.board, state_copy.board)
        self.assertEqual(self.state.shooters.keys(), state_copy.shooters.keys())
        # Shooter fields should be unchanged
        for sid in self.state.shooters:
            self.assertEqual(
                self.state.shooters[sid].accessible,
                state_copy.shooters[sid].accessible,
            )

    def test_flags_always_present(self):
        for args in ((self.state,), ("bad",), (self.state, "bad")):
            if len(args) == 1:
                report = audit_accessibility_report(args[0])
            else:
                report = audit_accessibility_report(args[0], observations=args[1])
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
