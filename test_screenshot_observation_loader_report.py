#!/usr/bin/env python3
"""Unit tests for screenshot_observation_loader.load_observed_level_report.

Non-breaking advisory wrapper. Surfaces TypeError/ValueError/OSError/JSONDecodeError
as ok=False. Synthetic offline fixtures only. No private evidence.
GAME_TAPS_ENABLED remains False. Never enables gameplay taps.
"""

import json
import tempfile
import unittest
from pathlib import Path

from screenshot_observation_loader import load_observed_level, load_observed_level_report


def _minimal_observation():
    board = [["cyan", "red"], ["blue", "cyan"]]
    rgb = [
        [[0, 255, 255], [255, 0, 0]],
        [[0, 0, 255], [0, 255, 255]],
    ]
    digest = "a" * 64
    return {
        "grid_size": [2, 2],
        "image_size": [200, 200],
        "bounds": [10, 10, 190, 190],
        "board": board,
        "raw_rgb": rgb,
        "counts": {"blue": 1, "cyan": 2, "red": 1},
        "snapshot_id": "sha256:" + digest,
        "board_snapshot_id": "sha256:" + digest,
        "source_sha256": digest,
        "capture_session_id": "synthetic-session",
        "captured_at": "2026-11-23T12:30:00+03:00",
        "timestamp_identified": False,
        "gameplay_verified": False,
        "vision_classification_verified": False,
        "game_taps_enabled": False,
    }


def _minimal_shooters():
    return {
        "visible_shooters": [],
        "capture_provenance": {
            "verified": False,
            "source_sha256": "a" * 64,
            "capture_session_id": "synthetic-session",
            "captured_at": "2026-11-23T12:30:00+03:00",
        },
    }


class TestLoadObservedLevelReport(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.obs_path = Path(self.tmpdir.name) / "observation.json"
        self.shooter_path = Path(self.tmpdir.name) / "shooters.json"
        self.obs_path.write_text(json.dumps(_minimal_observation()))
        self.shooter_path.write_text(json.dumps(_minimal_shooters()))

    def test_valid_synthetic_success(self):
        report = load_observed_level_report(self.obs_path, self.shooter_path, level=39)
        self.assertTrue(report["ok"], msg=report.get("error"))
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], tuple)
        state, audit = report["result"]
        self.assertEqual(state.level, 39)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(audit["game_taps_enabled"])
        self.assertFalse(audit["gameplay_verified"])
        self.assertFalse(audit["live_execution_allowed"])

    def test_bad_level_type(self):
        report = load_observed_level_report(self.obs_path, self.shooter_path, level="39")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("level must be an integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_negative_level(self):
        report = load_observed_level_report(self.obs_path, self.shooter_path, level=0)
        self.assertFalse(report["ok"])
        self.assertIn("level must be a positive integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_missing_file(self):
        report = load_observed_level_report(
            Path(self.tmpdir.name) / "missing.json", self.shooter_path
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertTrue("No such file" in (report["error"] or "") or "not found" in (report["error"] or "").lower())
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_malformed_json(self):
        bad = Path(self.tmpdir.name) / "bad.json"
        bad.write_text("{not valid json")
        report = load_observed_level_report(bad, self.shooter_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_contract_unchanged(self):
        direct = load_observed_level(self.obs_path, self.shooter_path, level=39)
        report = load_observed_level_report(self.obs_path, self.shooter_path, level=39)
        self.assertTrue(report["ok"])
        self.assertEqual(type(direct), type(report["result"]))
        self.assertEqual(direct[0].level, report["result"][0].level)
        self.assertEqual(direct[1]["snapshot_id"], report["result"][1]["snapshot_id"])


if __name__ == "__main__":
    unittest.main()
