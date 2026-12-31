#!/usr/bin/env python3
"""Unit tests for command_dispatcher system_status_report and send_command_report.

Confirms structural advisory results only, safety flags always False,
fail-closed on malformed inputs, underlying contracts preserved.
Pure offline. No private fixtures. Never enables taps.
"""

import unittest
from unittest.mock import patch

from command_dispatcher import (
    system_status_report,
    send_command_report,
    system_status,
    send_command,
    TAP_ENABLED,
)


class CommandDispatcherReportTests(unittest.TestCase):
    def test_system_status_report_success_and_flags(self):
        report = system_status_report()
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["live_execution_allowed"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["tap_enabled"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(TAP_ENABLED)

    def test_system_status_underlying_contract_unchanged(self):
        direct = system_status()
        report = system_status_report()
        self.assertEqual(set(direct.keys()), set(report["result"].keys()))
        self.assertEqual(direct["tap_enabled"], report["result"]["tap_enabled"])
        self.assertFalse(report["game_taps_enabled"])

    def test_send_command_report_type_error_fail_closed(self):
        for bad in (None, 123, [], {}):
            with self.subTest(bad=type(bad).__name__):
                report = send_command_report(bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertIn("must be a string", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_send_command_report_rejects_empty_and_unknown(self):
        report_empty = send_command_report("   ")
        self.assertTrue(report_empty["ok"])
        self.assertFalse(report_empty["result"])
        self.assertFalse(report_empty["game_taps_enabled"])

        report_unknown = send_command_report("UNKNOWN_CMD")
        self.assertTrue(report_unknown["ok"])
        self.assertFalse(report_unknown["result"])
        self.assertFalse(report_unknown["game_taps_enabled"])

    @patch("command_dispatcher.subprocess.run")
    def test_send_command_report_success_path_mocked(self, mock_run):
        mock_run.return_value.returncode = 0
        mock_run.return_value.stderr = ""
        report = send_command_report("PING")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        mock_run.assert_called_once()

    def test_safety_flags_present_on_error_and_success(self):
        success = system_status_report()
        error = send_command_report(None)
        for report in (success, error):
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_underlying_send_command_contract_unchanged(self):
        # Direct call still raises TypeError on bad type
        with self.assertRaises(TypeError):
            send_command(None)
        # Bool returns for valid/invalid strings still work (mocked or local fail-closed)
        self.assertIsInstance(send_command("UNKNOWN"), bool)


if __name__ == "__main__":
    unittest.main()
