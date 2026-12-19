#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for identity + snapshot sync + occupancy.

Chains identity_tracker.validate_observations to snapshot_sync.synchronise_audit
and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data.
Confirms advisory/structural outputs only, inputs not mutated, occupancy
provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed
TypeError/ValueError on malformed inputs.

Offline/advisory only. No private fixtures. No gameplay taps.
"""

import copy
import unittest
from datetime import datetime, timezone, timedelta

from identity_tracker import validate_observations
from snapshot_sync import synchronise_audit
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_identity_data():
    """Minimal valid synthetic identity observations, shooters, and positions."""
    shooters = {
        "s1": {"id": "s1", "color": "cyan"},
        "s2": {"id": "s2", "color": "red"},
    }
    positions = {
        "p1": {"id": "p1"},
        "p2": {"id": "p2"},
    }
    observations = [
        {
            "frame_id": "synthetic-frame-1",
            "position_id": "p1",
            "shooter_id": "s1",
            "verified": True,
        }
    ]
    return shooters, positions, observations


def _make_synthetic_snapshot_pair():
    """Minimal valid board/observation metadata pair for synchronise_audit."""
    now = datetime.now(timezone.utc)
    board = {
        "snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "synthetic-session-identity-01",
        "timestamp_identified": True,
        "captured_at": now.isoformat(),
    }
    observations = {
        "board_snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "synthetic-session-identity-01",
        "timestamp_identified": True,
        "captured_at": (now - timedelta(seconds=5)).isoformat(),
        "same_board_state_confirmed": True,
    }
    return board, observations


class IdentitySnapshotOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.shooters, self.positions, self.identity_observations = (
            _make_synthetic_identity_data()
        )
        self.original_identity_obs = copy.deepcopy(self.identity_observations)
        self.original_shooters = copy.deepcopy(self.shooters)
        self.original_positions = copy.deepcopy(self.positions)

        self.board_meta, self.obs_meta = _make_synthetic_snapshot_pair()
        self.original_board_meta = copy.deepcopy(self.board_meta)
        self.original_obs_meta = copy.deepcopy(self.obs_meta)

        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_identity_snapshot_occupancy_chain(self):
        """Chain identity validation to snapshot sync and occupancy_mask.

        Confirms:
        - identity_tracker returns empty errors only with explicit verified=True
        - snapshot sync is advisory (game_taps_enabled False, warning present)
        - occupancy provisional (verified=False)
        - inputs not mutated
        - main.GAME_TAPS_ENABLED remains False
        """
        # Identity validation (advisory; empty only when verified=True)
        errors = validate_observations(
            self.identity_observations, self.shooters, self.positions
        )
        self.assertEqual(errors, [])

        # Unverified identity is advisory failure, not a hard crash
        unverified = copy.deepcopy(self.identity_observations)
        unverified[0]["verified"] = False
        unverified_errors = validate_observations(
            unverified, self.shooters, self.positions
        )
        self.assertTrue(any("unverified identity" in e for e in unverified_errors))

        # Inputs not mutated by identity validation
        self.assertEqual(self.identity_observations, self.original_identity_obs)
        self.assertEqual(self.shooters, self.original_shooters)
        self.assertEqual(self.positions, self.original_positions)

        # Snapshot synchronisation (advisory only)
        sync_report = synchronise_audit(self.board_meta, self.obs_meta)
        self.assertIsInstance(sync_report, dict)
        self.assertIn("synchronised", sync_report)
        self.assertFalse(sync_report.get("game_taps_enabled", True))
        self.assertIn("warning", sync_report)
        self.assertFalse(sync_report.get("gameplay_verified", False))

        # Snapshot inputs not mutated
        self.assertEqual(self.board_meta, self.original_board_meta)
        self.assertEqual(self.obs_meta, self.original_obs_meta)

        # Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        # identity_tracker rejects non-list observations
        with self.assertRaises(TypeError):
            validate_observations("not-a-list", self.shooters, self.positions)

        # identity_tracker rejects non-dict shooters
        with self.assertRaises(TypeError):
            validate_observations(self.identity_observations, "bad", self.positions)

        # identity_tracker rejects non-dict observation items
        with self.assertRaises(TypeError):
            validate_observations([None], self.shooters, self.positions)

        # snapshot_sync rejects non-dict board
        with self.assertRaises(TypeError):
            synchronise_audit("not-a-dict", self.obs_meta)

        # snapshot_sync rejects non-dict observations
        with self.assertRaises(TypeError):
            synchronise_audit(self.board_meta, None)

        # occupancy_mask rejects non-list board
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")

        # occupancy_mask rejects non-rectangular board
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["cyan"], ["cyan", None]])


if __name__ == "__main__":
    unittest.main()
