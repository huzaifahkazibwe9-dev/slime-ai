#!/usr/bin/env python3
"""Synthetic fail-closed regressions for evidence_coordinator.audit_transition.

In-memory only. No private fixtures. Taps remain disabled.
"""

import unittest

from evidence_coordinator import audit_transition, is_edge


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
        self.assertFalse(report["gameplay_verified"])
        self.assertNotIn("actions_performed", report)  # audit_transition does not perform actions


    def test_audit_transition_interior_change_requires_review(self):
        previous = [["red", "blue", "a", "b", "c"], ["green", "yellow", "d", "e", "f"], ["g", "h", "i", "j", "k"], ["l", "m", "n", "o", "p"], ["q", "r", "s", "t", "u"]]
        current = [row[:] for row in previous]; current[2][2] = "cyan"
        report = audit_transition(previous, current)
        self.assertEqual(report["status"], "INTERIOR_CHANGE_REQUIRES_REVIEW")
        self.assertGreater(report["interior_changes"], 0)
        self.assertFalse(report["transition_verified"])
        self.assertFalse(report["game_taps_enabled"])

    def test_audit_transition_edge_only_change_requires_review(self):
        # 5x5 so edges are defined; change only an edge cell
        previous = [["a"] * 5 for _ in range(5)]
        current = [row[:] for row in previous]
        current[0][0] = "b"
        report = audit_transition(previous, current)
        self.assertEqual(report["status"], "EDGE_CHANGE_REQUIRES_REVIEW")
        self.assertGreater(report["edge_changes"], 0)
        self.assertEqual(report["interior_changes"], 0)
        self.assertFalse(report["game_taps_enabled"])

    def test_audit_transition_suspicious_uniform_edge_only(self):
        # 5x5, change 3 edge cells to the same new value
        previous = [["a"] * 5 for _ in range(5)]
        current = [row[:] for row in previous]
        current[0][0] = "x"
        current[0][1] = "x"
        current[0][2] = "x"
        report = audit_transition(previous, current)
        self.assertEqual(report["status"], "SUSPICIOUS_EDGE_ONLY_CHANGE")
        self.assertTrue(report["uniform_edge_replacement"])
        self.assertGreaterEqual(report["edge_changes"], 3)
        self.assertEqual(report["interior_changes"], 0)
        self.assertFalse(report["transition_verified"])
        self.assertFalse(report["game_taps_enabled"])

    def test_is_edge_rejects_too_small_board(self):
        with self.assertRaises(ValueError):
            is_edge(0, 0, 3, 3)

if __name__ == "__main__":
    unittest.main()
