import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import learner


class LearnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "learning.db"
        # Redirect the module-level DB path so each test is isolated.
        self.patcher = patch.object(learner, "DB", self.db_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_record_computes_success_and_rejects_invalid_source(self):
        ai = learner.Learner()
        self.assertEqual(ai.record("b1", "shooting", "red", "red", source="gameplay"), 1)
        self.assertEqual(ai.record("b1", "shooting", "red", "blue", source="test"), 0)
        with self.assertRaises(ValueError):
            ai.record("b1", "shooting", "a", "b", source="invalid")
        ai.close()

    def test_confidence_ignores_non_gameplay_sources(self):
        ai = learner.Learner()
        ai.record("b1", "shooting", "red", "red", source="gameplay")   # success
        ai.record("b1", "shooting", "red", "blue", source="gameplay")  # failure
        ai.record("b1", "shooting", "green", "green", source="test")   # ignored
        self.assertAlmostEqual(ai.confidence("shooting"), 0.5)
        self.assertEqual(ai.confidence("unknown"), 0.0)
        ai.close()

    def test_history_and_source_counts_filter_correctly(self):
        ai = learner.Learner()
        ai.record("b1", "shooting", "a", "a", source="gameplay")
        ai.record("b1", "moving", "b", "c", source="gameplay")
        ai.record("b1", "shooting", "x", "x", source="test")
        history = ai.history(limit=10)
        self.assertEqual(len(history), 2)
        # Newest first
        self.assertEqual(history[0][0], "moving")
        counts = dict(ai.source_counts())
        self.assertEqual(counts.get("gameplay"), 2)
        self.assertEqual(counts.get("test"), 1)
        ai.close()

    def test_empty_database_confidence_and_history(self):
        ai = learner.Learner()
        self.assertEqual(ai.confidence("shooting"), 0.0)
        self.assertEqual(ai.history(), [])
        self.assertEqual(ai.source_counts(), [])
        ai.close()

    def test_close_is_idempotent_safe(self):
        ai = learner.Learner()
        ai.close()
        # Second close should not raise
        ai.close()

    def test_record_rejects_non_string_inputs(self):
        ai = learner.Learner()
        for bad in (None, 42, [], {}, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    ai.record(bad, "shooting", "red", "red", "gameplay")
                with self.assertRaises(TypeError):
                    ai.record("board", bad, "red", "red", "gameplay")
                with self.assertRaises(TypeError):
                    ai.record("board", "shooting", bad, "red", "gameplay")
                with self.assertRaises(TypeError):
                    ai.record("board", "shooting", "red", bad, "gameplay")
                with self.assertRaises(TypeError):
                    ai.record("board", "shooting", "red", "red", bad)
        ai.close()


if __name__ == "__main__":
    unittest.main()
