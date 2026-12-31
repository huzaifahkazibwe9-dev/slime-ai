#!/usr/bin/env python3
"""Unit tests for level_loader.load_level_report.

Non-breaking advisory wrapper. Surfaces TypeError/ValueError/OSError/JSONDecodeError
as ok=False. Synthetic offline paths only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import json
import tempfile
import unittest
from pathlib import Path

from level_loader import load_level, load_level_report


class LoadLevelReportTests(unittest.TestCase):
    def test_non_integer_level_type_error(self):
        report = load_level_report(level="39")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("level must be an integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_negative_level_value_error(self):
        report = load_level_report(level=-1)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("level must be a positive integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_zero_level_value_error(self):
        report = load_level_report(level=0)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("level must be a positive integer", report["error"])

    def test_bad_observation_path_type_error(self):
        report = load_level_report(level=39, observation_path=123)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("observation_path must be a string or Path", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_bad_shooter_path_type_error(self):
        report = load_level_report(level=39, shooter_path=456)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("shooter_path must be a string or Path", report["error"])

    def test_missing_private_vision_file_oserror(self):
        """Public repository has no Level 39 vision data; must fail closed."""
        report = load_level_report()
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("No such file or directory", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_nonexistent_observation_path_oserror(self):
        report = load_level_report(level=39, observation_path="/nonexistent/path/observation.json")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        # FileNotFoundError message varies by OS but contains the path or "No such file"
        self.assertTrue(
            "No such file" in report["error"] or "not found" in report["error"].lower()
        )
        self.assertFalse(report["gameplay_verified"])

    def test_directory_as_observation_path_oserror(self):
        report = load_level_report(level=39, observation_path="/tmp")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Is a directory", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_underlying_contract_unchanged(self):
        """load_level still raises; report wrapper does not alter it."""
        with self.assertRaises(TypeError):
            load_level(level="not-an-int")
        with self.assertRaises(FileNotFoundError):
            load_level()

    def test_flags_always_present_on_error(self):
        report = load_level_report(level=-5)
        for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
            self.assertIn(key, report)
            self.assertFalse(report[key])


if __name__ == "__main__":
    unittest.main()
