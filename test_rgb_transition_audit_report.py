#!/usr/bin/env python3
"""Unit tests for rgb_transition_audit.audit_rgb_report.

Non-breaking advisory wrapper. Confirms safety flags are always present,
TypeError/ValueError are fail-closed into ok=False, valid synthetic inputs
succeed, and inputs are not mutated. Offline/advisory only. No private
fixtures. No gameplay taps.
"""

import copy
import unittest

from rgb_transition_audit import audit_rgb_report
import main


def _observation(board, size=(1080, 2220), grid=(5, 5)):
    return {
        "image_size": list(size),
        "grid_size": list(grid),
        "bounds": [0, 0, 100, 100],
        "raw_rgb": board,
    }


class RGBTransitionAuditReportTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            [[255, 255, 255] for _ in range(5)]
            for _ in range(5)
        ]
        self.prev = _observation(self.board)
        self.curr = _observation(
            [[cell[:] for cell in row] for row in self.board]
        )

    def test_valid_unchanged_succeeds(self):
        report = audit_rgb_report(self.prev, self.curr)
        self.assertTrue(report["ok"])
        self.assertIsNotNone(report["result"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["status"], "NO_SIGNIFICANT_RGB_CHANGE")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_valid_interior_change_succeeds(self):
        changed = [[cell[:] for cell in row] for row in self.board]
        changed[2][2] = [0, 255, 0]
        report = audit_rgb_report(self.prev, _observation(changed))
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["status"], "INTERIOR_RGB_CHANGES_DETECTED")
        self.assertEqual(report["result"]["interior_changes"], 1)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_type_error(self):
        for bad in (None, [], "str", 1, True):
            with self.subTest(bad=type(bad).__name__):
                report = audit_rgb_report(bad, self.curr)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

        report = audit_rgb_report(self.prev, None)
        self.assertFalse(report["ok"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_value_error_mismatched_size(self):
        bad_curr = _observation(self.board, size=(100, 100))
        report = audit_rgb_report(self.prev, bad_curr)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertIn("dimension", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_invalid_threshold(self):
        report = audit_rgb_report(self.prev, self.curr, threshold=True)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_always_present_even_on_error(self):
        report = audit_rgb_report(None, None)
        for key in (
            "ok",
            "result",
            "error",
            "game_taps_enabled",
            "live_execution_allowed",
            "gameplay_verified",
        ):
            self.assertIn(key, report)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_does_not_mutate_inputs(self):
        prev_copy = copy.deepcopy(self.prev)
        curr_copy = copy.deepcopy(self.curr)
        audit_rgb_report(self.prev, self.curr)
        self.assertEqual(self.prev, prev_copy)
        self.assertEqual(self.curr, curr_copy)
        # Also on error path
        audit_rgb_report(self.prev, None)
        self.assertEqual(self.prev, prev_copy)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
