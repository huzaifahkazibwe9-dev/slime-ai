import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import learner
import main


class LearnerRecordReportTests(unittest.TestCase):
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

    def test_valid_synthetic_record_succeeds(self):
        report = self.ai.record_report("b1", "shooting", "red", "red", source="gameplay")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], 1)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_valid_mismatch_returns_zero(self):
        report = self.ai.record_report("b1", "shooting", "red", "blue", source="test")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_non_string_inputs(self):
        for bad in (None, 42, [], {}, True):
            with self.subTest(bad=bad):
                report = self.ai.record_report(bad, "shooting", "red", "red", source="gameplay")
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIn("must be strings", report["error"])
                self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_invalid_source(self):
        report = self.ai.record_report("b1", "shooting", "red", "red", source="invalid")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Invalid observation source", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_success_and_error(self):
        ok_report = self.ai.record_report("b1", "shooting", "a", "a", source="gameplay")
        err_report = self.ai.record_report("b1", "shooting", "a", "b", source="bad")
        for r in (ok_report, err_report):
            self.assertIn("game_taps_enabled", r)
            self.assertIn("live_execution_allowed", r)
            self.assertIn("gameplay_verified", r)
            self.assertFalse(r["game_taps_enabled"])
            self.assertFalse(r["live_execution_allowed"])
            self.assertFalse(r["gameplay_verified"])

    def test_underlying_contract_preserved(self):
        # Direct call vs report on identical inputs (separate instances not needed;
        # we compare the integer result).
        direct = self.ai.record("b2", "moving", "left", "left", source="gameplay")
        report = self.ai.record_report("b3", "moving", "left", "left", source="gameplay")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)
        self.assertEqual(report["result"], 1)

    def test_default_source_is_gameplay(self):
        report = self.ai.record_report("b1", "shooting", "red", "red")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 1)
        counts = dict(self.ai.source_counts())
        self.assertEqual(counts.get("gameplay"), 1)


if __name__ == "__main__":
    unittest.main()
