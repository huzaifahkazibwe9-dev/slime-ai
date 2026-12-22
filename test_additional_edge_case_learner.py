#!/usr/bin/env python3
"""Additional edge-case regressions for learner.Learner confidence and history.

Pure offline synthetic tests. No private fixtures, no gameplay taps, no claims of verification.
"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import learner
import main


class AdditionalLearnerEdgeCaseTests(unittest.TestCase):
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

    def test_confidence_rejects_non_string_rule(self):
        for bad in (None, 42, [], {}, True, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    self.ai.confidence(bad)
        # Valid empty and normal still work
        self.assertEqual(self.ai.confidence(""), 0.0)
        self.assertEqual(self.ai.confidence("shooting"), 0.0)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_history_rejects_invalid_limit(self):
        for bad in (0, -1, True, False, 1.5, "10", [], {}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.ai.history(limit=bad)
        # Positive ints and None work
        self.assertEqual(self.ai.history(limit=5), [])
        self.assertEqual(self.ai.history(limit=None), [])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_valid_paths_do_not_claim_verification(self):
        self.ai.record("b1", "shooting", "red", "red", source="gameplay")
        conf = self.ai.confidence("shooting")
        self.assertEqual(conf, 1.0)
        hist = self.ai.history()
        self.assertEqual(len(hist), 1)
        # No verification flags exist on these return values
        self.assertIsInstance(conf, float)
        self.assertIsInstance(hist, list)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
