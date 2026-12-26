#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining snapshot_sync.synchronise_audit
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
snapshot synchronisation audit remains advisory (game_taps_enabled remains False;
planning_allowed_by_sync never enables taps; no gameplay verification claimed),
readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs
(type mismatches rejected before side effects).
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest
from datetime import datetime, timezone, timedelta

from snapshot_sync import synchronise_audit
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
        id="synth-snapshot-1",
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


def _make_synthetic_board_obs():
    now = datetime.now(timezone.utc)
    board = {
        "snapshot_id": "sha256:" + "b" * 64,
        "capture_session_id": "synthetic-session-01",
        "timestamp_identified": True,
        "captured_at": now.isoformat(),
    }
    observations = {
        "board_snapshot_id": "sha256:" + "b" * 64,
        "capture_session_id": "synthetic-session-01",
        "timestamp_identified": True,
        "captured_at": (now - timedelta(seconds=10)).isoformat(),
        "same_board_state_confirmed": True,
    }
    return board, observations


class SnapshotSyncAuditReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board_meta, self.observations = _make_synthetic_board_obs()
        self.original_board_meta = copy.deepcopy(self.board_meta)
        self.original_observations = copy.deepcopy(self.observations)
        self.colour_board = _make_synthetic_board()
        self.original_colour_board = copy.deepcopy(self.colour_board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain synchronise_audit -> readiness.assess -> occupancy_mask on pure synthetic data."""
        # 1. Snapshot sync audit remains advisory
        sync = synchronise_audit(self.board_meta, self.observations)
        self.assertIsInstance(sync, dict)
        self.assertTrue(sync.get("synchronised"))
        self.assertTrue(sync.get("planning_allowed_by_sync"))
        self.assertFalse(sync.get("game_taps_enabled", True))
        self.assertFalse(sync.get("gameplay_verified", False))
        self.assertIn("capture_freshness", sync)
        self.assertTrue(sync["capture_freshness"]["fresh"])

        # 2. Readiness stays diagnostic-only
        readiness = assess(
            self.state,
            audit={"status": "advisory"},
            calibration={"status": "provisional"},
            identity={"status": "unverified"},
            firing={"status": "advisory"},
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertIn("diagnostic_ready", readiness)

        # 3. Occupancy remains provisional
        occupancy = build_occupancy_mask(self.colour_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.board_meta, self.original_board_meta)
        self.assertEqual(self.observations, self.original_observations)
        self.assertEqual(self.colour_board, self.original_colour_board)
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.state.shooters, self.original_state.shooters)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Each stage rejects malformed inputs with TypeError/ValueError before side effects."""
        # synchronise_audit rejects non-dicts
        bad_pairs = [
            (None, {}),
            ({}, None),
            ("not-a-dict", {}),
            ({}, "not-a-dict"),
            (None, None),
        ]
        for board, obs in bad_pairs:
            with self.subTest(board=type(board).__name__, obs=type(obs).__name__):
                with self.assertRaises((TypeError, ValueError)):
                    synchronise_audit(board, obs)

        # Readiness rejects non-GameState
        with self.assertRaises(TypeError):
            assess(None, {}, {}, {}, {})

        # Occupancy rejects malformed boards
        bad_boards = [
            None,
            "not-a-board",
            [],
            [["red", 1]],  # non-string
            [["red", ""]],  # empty label
            [["red"], ["blue", "green"]],  # non-rectangular
        ]
        for bad in bad_boards:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises((TypeError, ValueError)):
                    build_occupancy_mask(bad)


if __name__ == "__main__":
    unittest.main()
