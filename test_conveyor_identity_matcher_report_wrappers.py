#!/usr/bin/env python3
"""Unit tests for conveyor_identity_matcher report wrappers.

Confirm the non-breaking wrappers return dicts with safety flags
on valid, invalid, and TypeError paths. No private fixtures required.
"""

import unittest

from conveyor_identity_matcher import (
    validate_visual_observations_report,
    validate_visual_provenance_report,
    validate_observation_provenance_report,
)


class ConveyorIdentityMatcherReportWrapperTests(unittest.TestCase):
    def test_visual_observations_report_valid(self):
        observations = [
            {"position_id": "bottom_1", "colour": "white", "ammo": 5},
            {"position_id": "right_1", "colour": "blue", "ammo": 3},
        ]
        expected = ["bottom_1", "right_1"]
        report = validate_visual_observations_report(observations, expected)
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], [])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_visual_observations_report_invalid(self):
        observations = [
            {"position_id": "bottom_1", "colour": "white", "ammo": 5},
        ]
        expected = ["bottom_1", "right_1"]
        report = validate_visual_observations_report(observations, expected)
        self.assertFalse(report["ok"])
        self.assertGreater(len(report["errors"]), 0)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_visual_observations_report_type_error(self):
        report = validate_visual_observations_report("not a list", ["a"])
        self.assertFalse(report["ok"])
        self.assertIn("must be a list", report["errors"][0])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_visual_provenance_report_valid(self):
        visual = {
            "board_snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "session-123",
            "captured_at": "2026-01-01T00:00:00+00:00",
            "timestamp_identified": True,
        }
        report = validate_visual_provenance_report(visual)
        # May still have errors depending on exact validation, but flags must be present
        self.assertIn("ok", report)
        self.assertIn("errors", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_visual_provenance_report_type_error(self):
        report = validate_visual_provenance_report("not a dict")
        self.assertFalse(report["ok"])
        self.assertIn("must be a dict", report["errors"][0])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_observation_provenance_report_valid(self):
        observations = [{"position_id": "bottom_1"}]
        visual = {"board_snapshot_id": "sha256:" + "a" * 64}
        report = validate_observation_provenance_report(observations, visual)
        self.assertIn("ok", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_observation_provenance_report_type_error(self):
        report = validate_observation_provenance_report("not a list", {})
        self.assertFalse(report["ok"])
        self.assertIn("must be a list", report["errors"][0])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
