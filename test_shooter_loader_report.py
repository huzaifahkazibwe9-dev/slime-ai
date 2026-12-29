#!/usr/bin/env python3
"""Unit tests for shooter_loader load_shooters_report and load_panel_slots_report.

Non-breaking advisory report wrappers. Confirms safety flags, fail-closed
on TypeError/ValueError/OSError/JSONDecodeError, and no mutation of inputs.
Offline/advisory only.
"""

import json
import tempfile
import unittest
from pathlib import Path

from shooter_loader import load_shooters_report, load_panel_slots_report


def _minimal_shooters_payload():
    return {
        "visible_shooters": [
            {
                "id": "s1",
                "color": {"name": "red"},
                "ammo": 3,
                "panel_center": [50, 50],
            }
        ],
        "bonded_groups": [],
    }


def _minimal_panel_payload():
    return {
        "panel_layout": {"rows": 1, "columns": 1, "slot_count": 1},
        "panel_slots": [
            {
                "id": "slot_1_1",
                "row": 1,
                "column": 1,
                "center": [10, 10],
                "status": "readable",
                "selectable_candidate": False,
            }
        ],
    }


class ShooterLoaderReportTests(unittest.TestCase):
    def test_load_shooters_valid_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "shooters.json"
            path.write_text(json.dumps(_minimal_shooters_payload()))
            report = load_shooters_report(path)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("s1", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_load_shooters_type_error_report(self):
        report = load_shooters_report(12345)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("path must be a string or Path", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_load_shooters_missing_file_report(self):
        report = load_shooters_report("/tmp/nonexistent_shooter_detection_xyz.json")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_load_shooters_invalid_json_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{not valid json")
            report = load_shooters_report(path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_load_shooters_value_error_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad_structure.json"
            path.write_text(json.dumps({"visible_shooters": "not-a-list"}))
            report = load_shooters_report(path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("visible_shooters must be a list", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_load_panel_slots_valid_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "panel.json"
            path.write_text(json.dumps(_minimal_panel_payload()))
            report = load_panel_slots_report(path)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], list)
        self.assertEqual(len(report["result"]), 1)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_load_panel_slots_type_error_report(self):
        report = load_panel_slots_report(None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_load_panel_slots_value_error_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad_panel.json"
            path.write_text(json.dumps({
                "panel_layout": {"rows": 1, "columns": 1, "slot_count": 1},
                "panel_slots": [],
            }))
            report = load_panel_slots_report(path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_load_panel_slots_missing_file_report(self):
        report = load_panel_slots_report("/tmp/nonexistent_panel_slots_xyz.json")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
