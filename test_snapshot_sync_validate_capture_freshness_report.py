#!/usr/bin/env python3
"""Synthetic offline tests for snapshot_sync.validate_capture_freshness_report.

These tests cover the non-breaking advisory wrapper only. They use no private
fixtures, do not enable gameplay taps, and do not claim device or human-reviewed
evidence.
"""

import unittest
from datetime import datetime, timezone, timedelta

from snapshot_sync import (
    validate_capture_freshness,
    validate_capture_freshness_report,
)


class ValidateCaptureFreshnessReportTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 11, 1, 12, 0, 0, tzinfo=timezone.utc)
        self.recent = (self.now - timedelta(seconds=10)).isoformat()

    def test_success_preserves_contract_and_safety_flags(self):
        report = validate_capture_freshness_report(
            self.recent, self.recent, now=self.now
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("fresh", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying function also carries safety flags.
        self.assertFalse(report["result"]["game_taps_enabled"])

    def test_direct_and_wrapper_agree_on_success(self):
        direct = validate_capture_freshness(
            self.recent, self.recent, now=self.now
        )
        report = validate_capture_freshness_report(
            self.recent, self.recent, now=self.now
        )
        self.assertEqual(report["result"], direct)

    def test_fail_closed_on_bad_now(self):
        report = validate_capture_freshness_report(
            self.recent, self.recent, now="not-a-datetime"
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertIn("timezone-aware", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_bad_thresholds(self):
        for bad in (None, -1, float("nan"), "300"):
            with self.subTest(bad=bad):
                report = validate_capture_freshness_report(
                    self.recent, self.recent, now=self.now,
                    max_age_seconds=bad,
                )
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertFalse(report["game_taps_enabled"])

    def test_does_not_mutate_inputs(self):
        ts1 = self.recent
        ts2 = self.recent
        report = validate_capture_freshness_report(ts1, ts2, now=self.now)
        self.assertEqual(ts1, self.recent)
        self.assertEqual(ts2, self.recent)
        self.assertTrue(report["ok"])

    def test_missing_timestamps_still_ok_with_not_fresh(self):
        report = validate_capture_freshness_report(None, None, now=self.now)
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"]["fresh"])
        self.assertFalse(report["game_taps_enabled"])

    def test_determinism(self):
        a = validate_capture_freshness_report(
            self.recent, self.recent, now=self.now
        )
        b = validate_capture_freshness_report(
            self.recent, self.recent, now=self.now
        )
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
