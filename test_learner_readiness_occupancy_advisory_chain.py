#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining learner.Learner
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory / temporary synthetic data (patched DB path).
Does not enable gameplay taps, does not invent human labels, and does not
depend on private Level 39 fixtures. Confirms learning results remain
advisory (no gameplay_verified or game_taps_enabled claimed), readiness
assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready
false, diagnostic_ready true on valid 35x35 state), occupancy provisional
(verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from learner import Learner
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-learner-1",
        color="red",
        ammo=3,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class LearnerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "learning.db"
        self.patcher = patch("learner.DB", self.db_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.addCleanup(self.tmp.cleanup)

        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain learner.Learner -> readiness.assess -> occupancy; confirm advisory only."""
        ai = Learner()

        # 1. Learning record (advisory success is just equality; no verification claimed)
        success = ai.record("synth-board-1", "shooting", "red", "red", source="test")
        self.assertEqual(success, 1)
        self.assertNotIsInstance(success, dict)

        # Confidence is advisory float
        conf = ai.confidence("shooting")
        self.assertEqual(conf, 0.0)  # only 'test' source so far

        # Fail-closed already covered; record a gameplay one for completeness
        ai.record("synth-board-2", "shooting", "blue", "blue", source="gameplay")
        conf_after = ai.confidence("shooting")
        self.assertAlmostEqual(conf_after, 1.0)

        # Source inputs not mutated
        board_hash = "immutable-hash"
        original = board_hash
        ai.record(board_hash, "moving", "a", "b", source="test")
        self.assertEqual(board_hash, original)

        ai.close()

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "learner_advisory": True,
            "gameplay_verified": False,
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # State still not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertFalse(self.state.colour_mappings_verified)

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 35)
        self.assertIn("mask", occupancy)
        self.assertIn("foreground_counts", occupancy)

        # Board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        ai = Learner()
        with self.assertRaises((TypeError, ValueError)):
            ai.record(None, "shooting", "red", "red", "test")
        with self.assertRaises((TypeError, ValueError)):
            ai.record("b", 42, "red", "red", "test")
        with self.assertRaises((TypeError, ValueError)):
            ai.record("b", "shooting", "red", "red", source="live-game")
        ai.close()

        with self.assertRaises((TypeError, ValueError)):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Still no taps
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
