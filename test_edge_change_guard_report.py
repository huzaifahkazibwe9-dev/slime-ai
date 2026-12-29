#!/usr/bin/env python3
"""Unit tests for edge_change_guard.inspect_edge_changes_report.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, and no mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from edge_change_guard import inspect_edge_changes_report


class EdgeChangeGuardReportTests(unittest.TestCase):
    def setUp(self):
        self.old = [["white"] * 3 for _ in range(3)]
        self.new = [row[:] for row in self.old]
        self.new[0][0] = "green"  # edge change

    def test_valid_edge_change_report(self):
        report = inspect_edge_changes_report(self.old, self.new)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["status"], "EDGE_CHANGE_REQUIRES_VALIDATION")
        self.assertEqual(report["result"]["edge_changes"], 1)
        self.assertFalse(report["result"]["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_unchanged_report(self):
        report = inspect_edge_changes_report(self.old, self.old)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["status"], "UNCHANGED")
        self.assertEqual(report["result"]["changed_cells"], 0)
        self.assertFalse(report["game_taps_enabled"])

    def test_type_error_report(self):
        report = inspect_edge_changes_report("not a board", self.new)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Boards must be lists", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_report(self):
        empty = []
        report = inspect_edge_changes_report(empty, empty)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("cannot be empty", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_no_mutation(self):
        old_copy = copy.deepcopy(self.old)
        new_copy = copy.deepcopy(self.new)
        inspect_edge_changes_report(self.old, self.new)
        self.assertEqual(self.old, old_copy)
        self.assertEqual(self.new, new_copy)

    def test_flags_always_present(self):
        for prev, curr in ((self.old, self.new), ("bad", self.new), ([], [])):
            report = inspect_edge_changes_report(prev, curr)
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
