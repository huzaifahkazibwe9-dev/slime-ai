#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for snapshot_sync.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest
from datetime import datetime, timezone, timedelta

from snapshot_sync import synchronise_audit, validate_capture_freshness
from occupancy_mask import build_occupancy_mask
import main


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


class SnapshotSyncAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board, self.observations = _make_synthetic_board_obs()
        self.original_board = copy.deepcopy(self.board)
        self.original_observations = copy.deepcopy(self.observations)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_snapshot_sync_advisory_chain(self):
        """Extend synthetic offline pipeline with synchronise_audit
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (game_taps_enabled / planning_allowed_by_sync
        only when synchronised, no gameplay verification claimed), inputs not
        mutated, occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        result = synchronise_audit(self.board, self.observations)
        self.assertIsInstance(result, dict)
        self.assertTrue(result.get("synchronised"))
        self.assertTrue(result.get("planning_allowed_by_sync"))
        self.assertFalse(result.get("game_taps_enabled", True))
        # No gameplay verification is claimed (key absent or False)
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertIn("capture_freshness", result)
        self.assertTrue(result["capture_freshness"]["fresh"])

        # Source inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.observations, self.original_observations)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_validate_capture_freshness_advisory(self):
        """validate_capture_freshness remains advisory and fail-closed."""
        now = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
        fresh = validate_capture_freshness(
            "2026-12-14T11:59:00+00:00",
            "2026-12-14T11:59:30+00:00",
            now=now,
        )
        self.assertTrue(fresh["fresh"])
        # No gameplay verification is claimed
        self.assertFalse(fresh.get("gameplay_verified", False))

        with self.assertRaises(ValueError):
            validate_capture_freshness(
                "2026-12-14T11:59:00+00:00",
                "2026-12-14T11:59:30+00:00",
                now=datetime(2026, 12, 14, 12, 0),  # naive
            )

        with self.assertRaises(TypeError):
            validate_capture_freshness(123, "2026-12-14T11:59:30+00:00", now=now)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError before any evaluation."""
        valid_board, valid_obs = self.board, self.observations

        with self.assertRaises(TypeError):
            synchronise_audit("not-a-dict", valid_obs)

        with self.assertRaises(TypeError):
            synchronise_audit(valid_board, "not-a-dict")

        with self.assertRaises(TypeError):
            synchronise_audit(None, valid_obs)

        # Non-string timestamps raise TypeError in freshness parsing
        bad_board = copy.deepcopy(valid_board)
        bad_board["captured_at"] = 12345
        with self.assertRaises(TypeError):
            synchronise_audit(bad_board, valid_obs)


if __name__ == "__main__":
    unittest.main()
