#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for resource_manager + readiness_coordinator.

Chains ResourceManager status/mode control to readiness_coordinator.assess and
occupancy_mask on pure in-memory synthetic data. Confirms advisory outputs only,
no input mutation, provisional occupancy, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/PermissionError on malformed or disallowed inputs.

Offline/advisory only. No private fixtures. No gameplay taps.
"""

import copy
import unittest

from game_state import GameState, Shooter
from readiness_coordinator import assess
from resource_manager import ResourceManager
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = [["cyan"] * size for _ in range(size)]
    state = GameState(board=board)
    shooter = Shooter(id="synth-rr1", color="cyan", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    state.colour_mappings_verified = False
    return state


class ResourceReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.manager = ResourceManager()
        self.state = _make_synthetic_state()
        self.original_board = copy.deepcopy(self.state.board)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_resource_readiness_occupancy_chain(self):
        """Chain ResourceManager to readiness.assess and occupancy_mask.

        Confirms:
        - ResourceManager stays advisory (PLAY blocked, game_taps_enabled False)
        - readiness report is diagnostic-only (autonomous_play_ready False)
        - occupancy provisional (verified=False)
        - inputs not mutated
        - main.GAME_TAPS_ENABLED remains False
        """
        # ResourceManager advisory path
        status = self.manager.status()
        self.assertEqual(status["mode"], "IDLE")
        self.assertFalse(status["game_taps_enabled"])
        self.assertFalse(self.manager.game_taps_enabled)

        status = self.manager.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertTrue(self.manager.can_process("ANALYSE"))
        self.assertFalse(self.manager.can_process("PLAY"))
        self.assertFalse(status["game_taps_enabled"])

        # PLAY remains blocked
        with self.assertRaises(PermissionError):
            self.manager.set_mode("PLAY")
        self.assertEqual(self.manager.mode.value, "ANALYSE")

        # Chain to readiness assess (diagnostic only)
        audit = {}
        calibration = {}
        identity = {}
        firing = {}
        report = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(report, dict)
        self.assertTrue(report.get("diagnostic_ready"))
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("autonomous_play_ready", True))
        self.assertFalse(report["checks"].get("colour_mappings_gameplay_verified", True))
        self.assertFalse(report["checks"].get("actual_firing_verified", True))
        self.assertGreater(report.get("accessible_shooters", 0), 0)

        # Original board not mutated by assess
        self.assertEqual(self.state.board, self.original_board)

        # Chain to occupancy_mask (provisional)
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
        """Confirm fail-closed TypeError / PermissionError on bad inputs."""
        # ResourceManager rejects non-string mode
        with self.assertRaises(TypeError):
            self.manager.set_mode(123)

        # ResourceManager rejects unknown mode
        with self.assertRaises(ValueError):
            self.manager.set_mode("INVALID_MODE")

        # can_process rejects non-string
        with self.assertRaises(TypeError):
            self.manager.can_process(None)

        # readiness.assess rejects non-GameState
        with self.assertRaises(TypeError):
            assess("not-a-state", {}, {}, {}, {})

        # readiness.assess rejects non-dict audit
        with self.assertRaises(TypeError):
            assess(self.state, "bad-audit", {}, {}, {})

        # occupancy_mask rejects non-list board
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")


if __name__ == "__main__":
    unittest.main()
