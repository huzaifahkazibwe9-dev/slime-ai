#!/usr/bin/env python3
"""Unit tests for evidence_coordinator.coordinate_report.

Non-breaking advisory wrapper around coordinate. Surfaces TypeError,
ValueError, OSError, FileNotFoundError, and JSONDecodeError as ok=False.
Synthetic offline only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import json
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from evidence_coordinator import coordinate, coordinate_report


class TestCoordinateReport(unittest.TestCase):
    def test_type_error_bad_image_path(self):
        report = coordinate_report(123)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("image_path", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_bad_baseline_path(self):
        report = coordinate_report("dummy.png", baseline_path=None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_file_not_found_surfaces_as_error(self):
        report = coordinate_report("/nonexistent/screenshot.png")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertTrue(
            "No such file" in report["error"] or "not found" in report["error"].lower()
            or isinstance(report["error"], str)
        )
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_surfaces_as_error(self):
        with patch("evidence_coordinator.coordinate", side_effect=ValueError("grid mismatch")):
            report = coordinate_report("any.png")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("grid mismatch", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_os_error_surfaces_as_error(self):
        with patch("evidence_coordinator.coordinate", side_effect=OSError("permission denied")):
            report = coordinate_report("any.png")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("permission denied", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_json_decode_error_surfaces_as_error(self):
        with patch("evidence_coordinator.coordinate", side_effect=json.JSONDecodeError("bad json", "", 0)):
            report = coordinate_report("any.png")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_error(self):
        report = coordinate_report(None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_synthetic_success_via_mock(self):
        fake_result = {
            "version": 1,
            "source_image": "synthetic.png",
            "gameplay_verified": False,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "transition": {"status": "UNCHANGED"},
        }
        with patch("evidence_coordinator.coordinate", return_value=fake_result):
            report = coordinate_report("synthetic.png")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["version"], 1)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying also carries flags
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])

    def test_underlying_contract_preservation_via_mock(self):
        fake_result = {"version": 1, "gameplay_verified": False, "actions_performed": False}
        with patch("evidence_coordinator.coordinate", return_value=fake_result) as mock_coord:
            report = coordinate_report("path.png", capture_session_id="sess1")
            mock_coord.assert_called_once()
        self.assertTrue(report["ok"])
        self.assertIs(report["result"], fake_result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
