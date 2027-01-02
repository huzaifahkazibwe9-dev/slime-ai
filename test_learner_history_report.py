#!/usr/bin/env python3
"""Unit tests for Learner.history_report advisory wrapper.

Offline/synthetic only. No private fixtures, no gameplay taps, no verification claims.
"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import learner
import main


class LearnerHistoryReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "learning.db"
        self.patcher = patch.object(learner, "DB", self.db_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.addCleanup(self.tmp.cleanup)
        self.ai = learner.Learner()

    def tearDown(self):
        self.ai.close()

    def test_valid_synthetic_history_succeeds(self):
        self.ai.record("b1", "shooting", "red", "red", source="gameplay")
        self.ai.record("b2", "shooting", "blue", "green", source="gameplay")
        report = self.ai.history_report(limit=10)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], list)
        self.assertEqual(len(report["result"]), 2)
        # Newest first
        self.assertEqual(report["result"][0][0], "shooting")
        self.assertEqual(report["result"][0][1], "blue")
        self.assertEqual(report["result"][0][2], "green")
        self.assertEqual(report["result"][0][3], 0)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_empty_history_returns_empty_list(self):
        report = self.ai.history_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], [])
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_limit_none_and_positive(self):
        self.ai.record("b1", "moving", "left", "left", source="gameplay")
        r1 = self.ai.history_report(limit=None)
        r2 = self.ai.history_report(limit=5)
        self.assertTrue(r1["ok"])
        self.assertTrue(r2["ok"])
        self.assertEqual(len(r1["result"]), 1)
        self.assertEqual(len(r2["result"]), 1)

    def test_valueerror_invalid_limit(self):
        for bad in (0, -1, True, False, 1.5, "10", [], {}):
            with self.subTest(bad=bad):
                report = self.ai.history_report(limit=bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIn("limit must be a positive integer", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_flags_present_on_success_and_error(self):
        self.ai.record("b1", "shooting", "a", "a", source="gameplay")
        ok_report = self.ai.history_report()
        err_report = self.ai.history_report(limit=0)
        for r in (ok_report, err_report):
            self.assertIn("game_taps_enabled", r)
            self.assertIn("live_execution_allowed", r)
            self.assertIn("gameplay_verified", r)
            self.assertFalse(r["game_taps_enabled"])
            self.assertFalse(r["live_execution_allowed"])
            self.assertFalse(r["gameplay_verified"])

    def test_underlying_contract_preserved(self):
        self.ai.record("b1", "shooting", "red", "red", source="gameplay")
        self.ai.record("b2", "moving", "up", "down", source="gameplay")
        direct = self.ai.history(limit=10)
        report = self.ai.history_report(limit=10)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)
        self.assertEqual(len(report["result"]), 2)

    def test_ignores_non_gameplay_sources(self):
        self.ai.record("b1", "shooting", "red", "red", source="test")
        self.ai.record("b2", "shooting", "blue", "blue", source="gameplay")
        report = self.ai.history_report()
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["result"]), 1)
        self.assertEqual(report["result"][0][1], "blue")


if __name__ == "__main__":
    unittest.main()
