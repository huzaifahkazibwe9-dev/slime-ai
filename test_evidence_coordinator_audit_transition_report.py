#!/usr/bin/env python3
"""Unit tests for evidence_coordinator.audit_transition_report.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, structural results on synthetic boards, and no
mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from evidence_coordinator import audit_transition_report


class EvidenceCoordinatorAuditTransitionReportTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "blue", "red"],
            ["blue", "green", "blue"],
            ["red", "blue", "red"],
        ]

    def test_valid_audit_transition_report(self):
        prev = copy.deepcopy(self.board)
        curr = copy.deepcopy(self.board)
        pass  # unchanged for valid path
        report = audit_transition_report(prev, curr)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation
        self.assertEqual(prev, self.board)

    def test_type_error_non_list(self):
        report = audit_transition_report("not a board", self.board)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_mismatched_rows(self):
        report = audit_transition_report(self.board, [["red"]])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_flags_on_failure(self):
        report = audit_transition_report(None, None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
