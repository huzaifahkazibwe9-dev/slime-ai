import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import learner
import main


class LearnerSourceCountsReportTests(unittest.TestCase):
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

    def test_source_counts_report_returns_counts(self):
        self.ai.record("b1", "shooting", "a", "a", source="gameplay")
        self.ai.record("b1", "moving", "b", "c", source="gameplay")
        self.ai.record("b1", "shooting", "x", "x", source="test")
        report = self.ai.source_counts_report()
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        counts = dict(report["result"])
        self.assertEqual(counts.get("gameplay"), 2)
        self.assertEqual(counts.get("test"), 1)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_empty_db_returns_empty_list(self):
        report = self.ai.source_counts_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], [])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present(self):
        report = self.ai.source_counts_report()
        self.assertIn("game_taps_enabled", report)
        self.assertIn("live_execution_allowed", report)
        self.assertIn("gameplay_verified", report)
        self.assertFalse(report["game_taps_enabled"])

    def test_underlying_contract_preserved(self):
        self.ai.record("b1", "shooting", "a", "a", source="gameplay")
        direct = self.ai.source_counts()
        report = self.ai.source_counts_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_ordered_by_source(self):
        self.ai.record("b1", "shooting", "a", "a", source="test")
        self.ai.record("b2", "shooting", "b", "b", source="gameplay")
        self.ai.record("b3", "shooting", "c", "c", source="gameplay")
        report = self.ai.source_counts_report()
        self.assertTrue(report["ok"])
        sources = [row[0] for row in report["result"]]
        self.assertEqual(sources, sorted(sources))
        counts = dict(report["result"])
        self.assertEqual(counts["gameplay"], 2)
        self.assertEqual(counts["test"], 1)

    def test_multiple_records_same_source(self):
        for i in range(5):
            self.ai.record(f"b{i}", "shooting", "x", "x", source="gameplay")
        self.ai.record("b_test", "moving", "y", "y", source="test")
        report = self.ai.source_counts_report()
        self.assertTrue(report["ok"])
        counts = dict(report["result"])
        self.assertEqual(counts["gameplay"], 5)
        self.assertEqual(counts["test"], 1)
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
