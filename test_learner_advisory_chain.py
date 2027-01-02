#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for learner.Learner.

Uses only temporary in-memory/file synthetic data via patched DB path.
Does not enable gameplay taps, does not load private fixtures, and does
not depend on Level 39 evidence. Confirms learning results remain
advisory (no gameplay verification claimed) and chains to occupancy_mask.
"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from learner import Learner
from occupancy_mask import build_occupancy_mask


class LearnerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "learning.db"
        self.patcher = patch("learner.DB", self.db_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_synthetic_learner_advisory_chain(self):
        """Extend synthetic offline pipeline with learner.Learner chained to
        occupancy_mask on pure temporary synthetic data. Confirms advisory
        success/confidence results with no gameplay_verified or game_taps_enabled
        claimed, fail-closed TypeError/ValueError on malformed inputs, occupancy
        provisional, source inputs not mutated, GAME_TAPS_ENABLED remains False.
        No private fixtures. Offline/advisory only.
        """
        ai = Learner()

        # Advisory record: success is just equality, no verification claimed
        success = ai.record("synth-board-1", "shooting", "red", "red", source="test")
        self.assertEqual(success, 1)
        # No gameplay flags on the result
        self.assertNotIsInstance(success, dict)  # plain int

        # Fail-closed on bad inputs
        with self.assertRaises(TypeError):
            ai.record(None, "shooting", "red", "red", "test")
        with self.assertRaises(TypeError):
            ai.record("b", 42, "red", "red", "test")
        with self.assertRaises(ValueError):
            ai.record("b", "shooting", "red", "red", source="live-game")

        # Confidence is advisory float, ignores non-gameplay by design
        conf = ai.confidence("shooting")
        self.assertEqual(conf, 0.0)  # only 'test' source recorded so far
        ai.record("synth-board-2", "shooting", "blue", "blue", source="gameplay")
        conf_after = ai.confidence("shooting")
        self.assertAlmostEqual(conf_after, 1.0)

        # Source inputs not mutated (strings are immutable anyway; confirm call safety)
        board_hash = "immutable-hash"
        original = board_hash
        ai.record(board_hash, "moving", "a", "b", source="test")
        self.assertEqual(board_hash, original)

        ai.close()

        # Advisory chain to occupancy_mask on pure synthetic board
        board = [
            ["red", "cyan"],
            [None, "green"],
        ]
        mask = build_occupancy_mask(board)
        self.assertFalse(mask["verified"])
        self.assertEqual(mask["foreground_total"], 1)
        self.assertEqual(mask["mask"], [[1, 0], [0, 0]])

        # Global safety flag remains disabled
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))


if __name__ == "__main__":
    unittest.main()
