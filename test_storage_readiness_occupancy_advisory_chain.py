#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining storage_rule_audit
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms storage rule audit remains advisory (live_execution_enabled and
gameplay_rule_verified remain false, reactivation_policy UNVERIFIED_KEEP_DISABLED),
readiness assessment stays diagnostic-only (game_taps_enabled and
autonomous_play_ready false, diagnostic_ready true), occupancy provisional
(verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed inputs.
"""

import copy
import unittest

from game_state import GameState, Shooter
from storage_rule_audit import audit_storage_rules
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-storage-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class StorageReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_storage_readiness_occupancy_advisory_chain(self):
        """Chain storage rule audit to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms storage audit remains advisory (live_execution_enabled and
        gameplay_rule_verified false, policy UNVERIFIED_KEEP_DISABLED),
        readiness remains diagnostic-only (game_taps_enabled and
        autonomous_play_ready false, diagnostic_ready true), occupancy
        provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED
        remains False, and fail-closed TypeError/ValueError on malformed inputs.
        """
        # 1. Storage rule audit (advisory; never claims gameplay verification)
        report = audit_storage_rules()
        self.assertIsInstance(report, dict)
        self.assertEqual(report["audit"], "Build11W_storage_rule_audit")
        self.assertFalse(report["live_execution_enabled"])
        self.assertFalse(report["gameplay_rule_verified"])
        self.assertEqual(report["reactivation_policy"], "UNVERIFIED_KEEP_DISABLED")
        self.assertTrue(report.get("zero_ammo_only_return"))
        self.assertFalse(report.get("reactivation_restores_ammo"))
        self.assertTrue(report.get("reactivation_disabled_by_default"))

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "storage_rule_advisory": True,
            "reactivation_policy": report["reactivation_policy"],
            "live_execution_enabled": report["live_execution_enabled"],
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_state_board)

        # 3. Occupancy mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})  # bad state
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, None, {}, {}, {})  # bad audit
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
