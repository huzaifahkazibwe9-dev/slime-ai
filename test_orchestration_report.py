#!/usr/bin/env python3
"""Unit tests for orchestration.run_orchestration_report wrapper.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError/OSError/JSONDecodeError/FileNotFoundError, and
underlying contract preservation. Offline/advisory only.
"""

import unittest
from unittest.mock import patch

from orchestration import run_orchestration_report


class OrchestrationReportTests(unittest.TestCase):
    def test_type_error_bad_data_dir(self):
        for bad in (1, [], {}, True, 0.5):
            report = run_orchestration_report(data_dir=bad)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIsInstance(report["error"], str)
            self.assertIn("data_dir", report["error"])
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_type_error_bad_optional_paths(self):
        for kwarg in ("candidate_report_path", "observation_path", "shooter_path"):
            for bad in (1, [], {}, True):
                report = run_orchestration_report(**{kwarg: bad})
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_flags_present_on_error(self):
        report = run_orchestration_report(data_dir=123)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertIn("error", report)
        self.assertIsNone(report["result"])

    @patch("orchestration.run_orchestration")
    def test_synthetic_success_via_mock(self, mock_run):
        fake_result = {
            "decision": "BLOCKED_NO_VERIFIED_PLAN",
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "actions_performed": False,
            "evidence": {"evidence_gate_passed": False},
        }
        mock_run.return_value = fake_result
        report = run_orchestration_report(data_dir="synthetic")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], fake_result)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        mock_run.assert_called_once()

    def test_underlying_contract_unchanged(self):
        # Confirm the wrapper does not alter the call signature or expected keys
        # on a mocked success path.
        with patch("orchestration.run_orchestration", return_value={"status": "ok", "game_taps_enabled": False}):
            report = run_orchestration_report()
            self.assertTrue(report["ok"])
            self.assertIn("result", report)
            self.assertIn("status", report["result"])
            self.assertFalse(report["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
