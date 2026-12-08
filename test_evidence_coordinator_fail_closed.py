#!/usr/bin/env python3
"""Synthetic fail-closed regressions for evidence_coordinator.audit_transition.

In-memory only. No private fixtures. Taps remain disabled.
"""

import unittest

from evidence_coordinator import audit_transition


class EvidenceCoordinatorFailClosedTests(unittest.TestCase):
    def test_audit_transition_rejects_non_list_boards(self):
        with self.assertRaises(TypeError):
            audit_transition("not-a-list", [["red"]])
        with self.assertRaises(TypeError):
            audit_transition([["red"]], None)

    def test_audit_transition_rejects_mismatched_dimensions(self):
        with self.assertRaises(ValueError):
            audit_transition([["red"]], [["red", "blue"]])

    def test_audit_transition_rejects_non_list_rows(self):
        with self.assertRaises(TypeError):
            audit_transition([["red"], "not-a-row"], [["red"], ["blue"]])

    def test_audit_transition_rejects_non_rectangular(self):
        with self.assertRaises(ValueError):
            audit_transition([["red", "blue"], ["red"]], [["red", "blue"], ["red", "blue"]])

    def test_audit_transition_valid_identical_boards_produce_advisory_report(self):
        board = [["red", None], [None, "blue"]]
        report = audit_transition(board, board)
        self.assertIsInstance(report, dict)
        self.assertEqual(report.get("status"), "UNCHANGED")
        self.assertFalse(report.get("transition_verified", True))
        self.assertFalse(report.get("tile_removals_verified", True))
        self.assertFalse(report.get("game_taps_enabled", True))
        # Must not claim gameplay verification.
        self.assertNotIn("gameplay_verified", report)
        self.assertNotIn("actions_performed", report)


if __name__ == "__main__":
    unittest.main()
