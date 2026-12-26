#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining snapshot_sync.synchronise_bundle
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms synchronise_bundle remains advisory (synchronised may be true or false
on synthetic provenance, but game_taps_enabled and actions_performed remain false;
planning_allowed_by_sync never enables taps), readiness assessment stays
diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true), occupancy provisional (verified=False), inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs. Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest
from datetime import datetime, timezone, timedelta

from snapshot_sync import synchronise_bundle
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_artifacts():
    """Minimal valid synthetic board + artifacts with matching provenance."""
    now = datetime.now(timezone.utc)
    ts = now.isoformat()
    snapshot_id = "sha256:" + "c" * 64
    session = "synthetic-offline-not-a-game-capture"
    board = {
        "snapshot_id": snapshot_id,
        "capture_session_id": session,
        "timestamp_identified": True,
        "captured_at": ts,
        "source_sha256": "c" * 64,
    }
    base = {
        "board_snapshot_id": snapshot_id,
        "capture_session_id": session,
        "timestamp_identified": True,
        "captured_at": ts,
        "source_sha256": "c" * 64,
    }
    conveyor = dict(base)
    conveyor["observations"] = [{
        "board_snapshot_id": snapshot_id,
        "capture_session_id": session,
        "timestamp_identified": True,
        "captured_at": ts,
    }]
    candidates = dict(base)
    candidates["tracks"] = {
        "left": {
            "board_snapshot_id": snapshot_id,
            "capture_session_id": session,
            "timestamp_identified": True,
            "captured_at": ts,
            "observations": [{
                "board_snapshot_id": snapshot_id,
                "capture_session_id": session,
                "timestamp_identified": True,
                "captured_at": ts,
            }],
        }
    }
    identity = dict(base)
    planning = dict(base)
    return board, conveyor, identity, candidates, planning


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-sync-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class SnapshotSyncBundleReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board, self.conveyor, self.identity, self.candidates, self.planning = (
            _make_synthetic_artifacts()
        )
        self.original_board = copy.deepcopy(self.board)
        self.original_conveyor = copy.deepcopy(self.conveyor)
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None

    def test_synthetic_snapshot_sync_bundle_readiness_occupancy_advisory_chain(self):
        """Chain synchronise_bundle -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and malformed inputs raise TypeError/ValueError before any
        side effects. No private fixtures. Offline/advisory only.
        """
        # Happy path: matching provenance yields synchronised=True but still advisory
        result = synchronise_bundle(
            self.board, self.conveyor, self.identity, self.candidates, self.planning
        )
        self.assertIsInstance(result, dict)
        self.assertTrue(result.get("synchronised"))
        self.assertTrue(result.get("planning_allowed_by_sync"))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("actions_performed", True))
        self.assertIn("warning", result)
        self.assertIn("never inferred", result["warning"])

        # Derive incomplete advisory dict for readiness (do not claim verification)
        advisory = {
            "gameplay_verified": False,
            "game_taps_enabled": False,
            "planning_evidence_verified": False,
            "conveyor_identity_verified": False,
            "snapshot_sync_synchronised": result["synchronised"],
        }
        calibration = {"verified": False}
        identity = {"verified": False}
        firing = {"verified": False}
        readiness = assess(self.state, advisory, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))

        # Occupancy remains provisional
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertIn("mask", occupancy)

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.conveyor, self.original_conveyor)
        self.assertEqual(self.state.board, self.original_state_board)

        # GAME_TAPS_ENABLED remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Fail-closed on malformed inputs
        with self.assertRaises((TypeError, ValueError)):
            synchronise_bundle({"captured_at": 123}, {}, {}, {}, {})  # bad timestamp type
        with self.assertRaises((TypeError, ValueError)):
            assess("not-a-state", advisory, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)

        # Mismatched provenance is still advisory (synchronised=False)
        mismatched = copy.deepcopy(self.conveyor)
        mismatched["board_snapshot_id"] = "sha256:" + "d" * 64
        mismatch_result = synchronise_bundle(
            self.board, mismatched, self.identity, self.candidates, self.planning
        )
        self.assertFalse(mismatch_result.get("synchronised"))
        self.assertFalse(mismatch_result.get("planning_allowed_by_sync"))
        self.assertFalse(mismatch_result.get("game_taps_enabled", True))
        self.assertFalse(mismatch_result.get("actions_performed", True))


if __name__ == "__main__":
    unittest.main()
