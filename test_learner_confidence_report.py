import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import learner
import main


class LearnerConfidenceReportTests(unittest.TestCase):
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

    def test_valid_synthetic_confidence_succeeds(self):
        self.ai.record("b1", "shooting", "red", "red", source="gameplay")
        self.ai.record("b2", "shooting", "red", "blue", source="gameplay")
        report = self.ai.confidence_report("shooting")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertAlmostEqual(report["result"], 0.5)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_empty_rule_returns_zero(self):
        report = self.ai.confidence_report("never-seen")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0.0)
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_non_string_rule(self):
        for bad in (None, 42, [], {}, True):
            with self.subTest(bad=bad):
                report = self.ai.confidence_report(bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIn("must be a string", report["error"])
                self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_success_and_error(self):
        self.ai.record("b1", "moving", "left", "left", source="gameplay")
        ok_report = self.ai.confidence_report("moving")
        err_report = self.ai.confidence_report(None)
        for r in (ok_report, err_report):
            self.assertIn("game_taps_enabled", r)
            self.assertIn("live_execution_allowed", r)
            self.assertIn("gameplay_verified", r)
            self.assertFalse(r["game_taps_enabled"])
            self.assertFalse(r["live_execution_allowed"])
            self.assertFalse(r["gameplay_verified"])

    def test_underlying_contract_preserved(self):
        self.ai.record("b1", "shooting", "a", "a", source="gameplay")
        direct = self.ai.confidence("shooting")
        report = self.ai.confidence_report("shooting")
        self.assertTrue(report["ok"])
        self.assertAlmostEqual(report["result"], direct)
        self.assertAlmostEqual(report["result"], 1.0)

    def test_ignores_non_gameplay_sources(self):
        self.ai.record("b1", "shooting", "red", "red", source="test")
        report = self.ai.confidence_report("shooting")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0.0)


if __name__ == "__main__":
    unittest.main()
