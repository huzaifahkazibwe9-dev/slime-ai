#!/usr/bin/env python3
"""Synthetic offline regressions for capture_provenance report wrappers.

Confirm non-breaking advisory reports include explicit safety flags
(game_taps_enabled=False, live_execution_allowed=False, gameplay_verified=False),
correct ok/error behaviour on valid and invalid inputs, and no side effects.
GAME_TAPS_ENABLED remains False. Offline/advisory only.
No private fixtures. No gameplay taps.
"""

import unittest
from capture_provenance import (
    parse_aware_capture_timestamp_report,
    validate_capture_session_id_report,
    parse_exif_capture_time_report,
)
import main


class CaptureProvenanceReportWrapperTests(unittest.TestCase):
    def test_parse_aware_timestamp_report_valid_and_none(self):
        result = parse_aware_capture_timestamp_report("2026-11-23T12:30:00+03:00")
        self.assertTrue(result["ok"])
        self.assertEqual(result["timestamp"], "2026-11-23T12:30:00+03:00")
        self.assertIsNone(result["error"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_verified"])

        result = parse_aware_capture_timestamp_report(None)
        self.assertTrue(result["ok"])
        self.assertIsNone(result["timestamp"])
        self.assertIsNone(result["error"])
        self.assertFalse(result["game_taps_enabled"])

    def test_parse_aware_timestamp_report_invalid_inputs(self):
        for bad in (123, [], True, 1.5, b"bytes", "yesterday", "2026-11-23T12:30:00"):
            with self.subTest(bad=repr(bad)):
                result = parse_aware_capture_timestamp_report(bad)
                self.assertFalse(result["ok"])
                self.assertIsNone(result["timestamp"])
                self.assertIsInstance(result["error"], str)
                self.assertFalse(result["game_taps_enabled"])
                self.assertFalse(result["live_execution_allowed"])
                self.assertFalse(result["gameplay_verified"])

    def test_validate_session_id_report_valid_and_none(self):
        result = validate_capture_session_id_report("session-2026-11-23-A")
        self.assertTrue(result["ok"])
        self.assertEqual(result["session_id"], "session-2026-11-23-A")
        self.assertIsNone(result["error"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_verified"])

        result = validate_capture_session_id_report(None)
        self.assertTrue(result["ok"])
        self.assertIsNone(result["session_id"])
        self.assertIsNone(result["error"])

    def test_validate_session_id_report_invalid_inputs(self):
        for bad in (123, [], True, "", " ", "a" * 130, "bad id!", None):
            if bad is None:
                continue
            with self.subTest(bad=repr(bad)):
                result = validate_capture_session_id_report(bad)
                self.assertFalse(result["ok"])
                self.assertIsNone(result["session_id"])
                self.assertIsInstance(result["error"], str)
                self.assertFalse(result["game_taps_enabled"])
                self.assertFalse(result["gameplay_verified"])

    def test_parse_exif_report_valid_and_absent(self):
        exif = {36867: "2026:11:23 12:30:00", 36881: "+03:00"}
        result = parse_exif_capture_time_report(exif)
        self.assertTrue(result["ok"])
        self.assertEqual(result["timestamp"], "2026-11-23T12:30:00+03:00")
        self.assertIsNone(result["error"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_verified"])

        for absent in (None, {}, {36867: "2026:11:23 12:30:00"}, "not-a-dict"):
            with self.subTest(absent=repr(absent)):
                result = parse_exif_capture_time_report(absent)
                self.assertFalse(result["ok"])
                self.assertIsNone(result["timestamp"])
                self.assertIsNone(result["error"])
                self.assertFalse(result["game_taps_enabled"])

    def test_safety_flags_and_no_taps(self):
        for report in (
            parse_aware_capture_timestamp_report("2026-11-23T12:30:00Z"),
            validate_capture_session_id_report("ok"),
            parse_exif_capture_time_report({}),
        ):
            self.assertIn("game_taps_enabled", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
