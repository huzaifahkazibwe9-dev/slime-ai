#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for readiness_coordinator.assess.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = [["cyan"] * size for _ in range(size)]
    state = GameState(board=board)
    # Add one accessible shooter so accessible count is non-zero
    shooter = Shooter(id="synth1", color="cyan", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    state.colour_mappings_verified = False
    return state


class ReadinessCoordinatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_board = copy.deepcopy(self.state.board)

    def test_synthetic_readiness_assess_advisory_chain(self):
        """Extend synthetic offline pipeline with readiness_coordinator.assess
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (all live flags false, diagnostic_ready),
        original board unchanged, occupancy provisional (verified=False),
        and fail-closed TypeError on invalid inputs. No private fixtures.
        Offline/advisory only.
        """
        audit = {}
        calibration = {}
        identity = {}
        firing = {}

        report = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["diagnostic_ready"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["autonomous_play_ready"])
        self.assertIn("checks", report)
        self.assertFalse(report["checks"]["colour_mappings_gameplay_verified"])
        self.assertFalse(report["checks"]["actual_firing_verified"])
        self.assertGreater(report["accessible_shooters"], 0)
        self.assertEqual(report["remaining_pixels"], 35 * 35)

        # Original board is never mutated
        self.assertEqual(self.state.board, self.original_board)

        # Chain the board to occupancy_mask
        occupancy = build_occupancy_mask(self.state.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            assess("not-a-state", audit, calibration, identity, firing)
        with self.assertRaises(TypeError):
            assess(None, audit, calibration, identity, firing)
        with self.assertRaises(TypeError):
            assess(self.state, "not-dict", calibration, identity, firing)
        with self.assertRaises(TypeError):
            assess(self.state, audit, None, identity, firing)
        with self.assertRaises(TypeError):
            assess(self.state, audit, calibration, 123, firing)
        with self.assertRaises(TypeError):
            assess(self.state, audit, calibration, identity, "bad")

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("gameplay_verified", False))
        self.assertFalse(report.get("live_execution_allowed", False))


if __name__ == "__main__":
    unittest.main()
