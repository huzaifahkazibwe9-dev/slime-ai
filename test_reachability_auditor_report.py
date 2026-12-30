#!/usr/bin/env python3
"""Unit tests for reachability_auditor.audit_report.

Non-breaking advisory wrapper. Confirms safety flags are always present,
TypeError/ValueError are fail-closed into ok=False, and GAME_TAPS_ENABLED
remains False. Offline/advisory only. No private fixtures. No gameplay taps.
"""

import unittest

from reachability_auditor import audit_report
import main


class ReachabilityAuditorReportTests(unittest.TestCase):
    def test_fail_closed_on_type_error(self):
        for bad in (None, [], "str", 1, True):
            with self.subTest(bad=bad):
                report = audit_report(bad, {}, {})
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

        report = audit_report({}, None, {})
        self.assertFalse(report["ok"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_value_error(self):
        board_data = {"board": [["red"]], "verified_by_user": True}
        calibration = {"verified_by_user": False, "image_size": [10, 10], "shooters": []}
        observations = {}
        report = audit_report(board_data, calibration, observations)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_flags_always_present_even_on_error(self):
        report = audit_report(None, None, None)
        for key in ("ok", "result", "error", "game_taps_enabled",
                    "live_execution_allowed", "gameplay_verified"):
            self.assertIn(key, report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_does_not_mutate_inputs_on_error(self):
        board_data = {"board": [["cyan"]], "verified_by_user": True}
        calibration = {"verified_by_user": True, "image_size": [10, 10], "shooters": []}
        observations = {"observations": []}
        original = (str(board_data), str(calibration), str(observations))
        audit_report(board_data, calibration, observations)
        self.assertEqual((str(board_data), str(calibration), str(observations)), original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
