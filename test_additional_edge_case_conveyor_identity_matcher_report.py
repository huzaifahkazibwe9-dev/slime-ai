#!/usr/bin/env python3
"""Additional synthetic offline edge-case tests for conveyor_identity_matcher report wrappers.

Covers TypeError/ValueError fail-closed paths, empty/None inputs, invalid colours,
bool/negative ammunition, duplicate/missing positions, malformed provenance,
and consistent safety flags. No private fixtures. Offline/advisory only.
Never enables gameplay taps.
"""

import unittest

from conveyor_identity_matcher import (
    validate_visual_observations_report,
    validate_visual_provenance_report,
    validate_observation_provenance_report,
)


class TestAdditionalConveyorIdentityMatcherReportEdges(unittest.TestCase):
    def _assert_safety(self, report):
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_observations_none_and_empty_fail_closed(self):
        for bad in (None, "string", 123, {}):
            report = validate_visual_observations_report(bad, ["pos1"])
            self.assertFalse(report["ok"])
            self.assertTrue(any("list" in e.lower() for e in report["errors"]))
            self._assert_safety(report)

        report = validate_visual_observations_report([], ["pos1"])
        self.assertFalse(report["ok"])
        self.assertTrue(any("Expected" in e for e in report["errors"]))
        self._assert_safety(report)

    def test_invalid_colour_and_ammo_fail_closed(self):
        observations = [
            {"position_id": "pos1", "colour": "invalid", "ammo": 5},
        ]
        report = validate_visual_observations_report(observations, ["pos1"])
        self.assertFalse(report["ok"])
        self.assertTrue(any("invalid colour" in e.lower() for e in report["errors"]))
        self._assert_safety(report)

        observations = [
            {"position_id": "pos1", "colour": "white", "ammo": True},
        ]
        report = validate_visual_observations_report(observations, ["pos1"])
        self.assertFalse(report["ok"])
        self.assertTrue(any("ammunition" in e.lower() for e in report["errors"]))
        self._assert_safety(report)

        observations = [
            {"position_id": "pos1", "colour": "white", "ammo": -1},
        ]
        report = validate_visual_observations_report(observations, ["pos1"])
        self.assertFalse(report["ok"])
        self.assertTrue(any("ammunition" in e.lower() for e in report["errors"]))
        self._assert_safety(report)

    def test_duplicate_and_missing_positions(self):
        observations = [
            {"position_id": "pos1", "colour": "white", "ammo": 1},
            {"position_id": "pos1", "colour": "blue", "ammo": 2},
        ]
        report = validate_visual_observations_report(observations, ["pos1", "pos2"])
        self.assertFalse(report["ok"])
        self.assertTrue(any("Duplicate" in e or "Missing" in e for e in report["errors"]))
        self._assert_safety(report)

    def test_valid_observations_success(self):
        observations = [
            {"position_id": "bottom_1", "colour": "white", "ammo": 5},
            {"position_id": "right_1", "colour": "blue", "ammo": 0},
        ]
        report = validate_visual_observations_report(observations, ["bottom_1", "right_1"])
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], [])
        self._assert_safety(report)

    def test_provenance_none_and_malformed_fail_closed(self):
        for bad in (None, "string", [], 0):
            report = validate_visual_provenance_report(bad)
            self.assertFalse(report["ok"])
            self.assertTrue(any("dict" in e.lower() for e in report["errors"]))
            self._assert_safety(report)

        visual = {
            "board_snapshot_id": "not-sha",
            "capture_session_id": "session-123",
            "captured_at": "2026-01-01T00:00:00+00:00",
            "timestamp_identified": True,
        }
        report = validate_visual_provenance_report(visual)
        self.assertFalse(report["ok"])
        self.assertTrue(any("sha256" in e.lower() for e in report["errors"]))
        self._assert_safety(report)

        visual = {
            "board_snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "session-123",
            "captured_at": "not-a-date",
            "timestamp_identified": True,
        }
        report = validate_visual_provenance_report(visual)
        self.assertFalse(report["ok"])
        self.assertTrue(any("ISO" in e or "captured_at" in e for e in report["errors"]))
        self._assert_safety(report)

    def test_observation_provenance_conflicts(self):
        observations = [
            {"position_id": "pos1", "board_snapshot_id": "sha256:different"},
        ]
        visual = {"board_snapshot_id": "sha256:" + "a" * 64}
        report = validate_observation_provenance_report(observations, visual)
        self.assertFalse(report["ok"])
        self.assertTrue(any("conflicts" in e.lower() for e in report["errors"]))
        self._assert_safety(report)

    def test_observation_provenance_type_errors_fail_closed(self):
        report = validate_observation_provenance_report(None, {})
        self.assertFalse(report["ok"])
        self.assertIn("list", report["errors"][0].lower())
        self._assert_safety(report)

        report = validate_observation_provenance_report([], None)
        self.assertFalse(report["ok"])
        self.assertIn("dict", report["errors"][0].lower())
        self._assert_safety(report)

    def test_safety_flags_on_all_paths(self):
        cases = [
            validate_visual_observations_report([], []),
            validate_visual_observations_report(None, []),
            validate_visual_provenance_report({}),
            validate_visual_provenance_report(None),
            validate_observation_provenance_report([], {}),
            validate_observation_provenance_report(None, {}),
        ]
        for report in cases:
            self._assert_safety(report)
            self.assertIn("ok", report)
            self.assertIn("errors", report)


if __name__ == "__main__":
    unittest.main()
