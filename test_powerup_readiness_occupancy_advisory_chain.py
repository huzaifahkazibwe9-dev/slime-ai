#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining powerup_planner.evaluate_powerup_candidates
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms the power-up evaluation remains advisory (no game actions, state
unchanged), readiness assessment stays diagnostic-only, occupancy is provisional,
inputs are not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
behaviour on malformed inputs.
"""

import copy
import unittest

from game_state import GameState, Shooter
from powerups import PowerUpInventory
from powerup_planner import evaluate_powerup_candidates
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for power-up evaluation and readiness."""
    board = [["cyan"] * size for _ in range(size)]
    # Introduce a few coloured cells so colour counts are non-trivial
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-pu-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class PowerUpReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_board = copy.deepcopy(self.state.board)
        self.inventory = PowerUpInventory(
            gold=40,
            prices={"angel_slime": 10, "extra_tray": 5},
            charges={"angel_slime": 1, "extra_tray": 0},
        )
        self.original_gold = self.inventory.gold
        self.original_charges = copy.deepcopy(self.inventory.charges)
        self.occupancy_board = [
            ["cyan", None, "red"],
            [None, "blue", None],
            ["cyan", None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_powerup_readiness_occupancy_advisory_chain(self):
        """Chain power-up candidate evaluation to readiness assessment to occupancy mask
        on pure in-memory synthetic data.

        Confirms evaluation is advisory (game_action_performed false, state and
        inventory unchanged), readiness remains diagnostic-only
        (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true),
        occupancy provisional (verified=False), inputs not mutated,
        GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
        on malformed inputs.
        """
        # 1. Power-up candidate evaluation (advisory only)
        report = evaluate_powerup_candidates(self.state, self.inventory)
        self.assertIsInstance(report, dict)
        self.assertTrue(report.get("eligible", False))
        self.assertFalse(report.get("game_action_performed", True))
        self.assertTrue(report.get("state_unchanged", False))
        self.assertTrue(report.get("inventory_unchanged", False))
        self.assertIn("candidates", report)
        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_board)
        self.assertEqual(self.inventory.gold, self.original_gold)
        self.assertEqual(self.inventory.charges, self.original_charges)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "powerup_evaluation_advisory": True,
            "candidates_count": len(report.get("candidates", [])),
            "eligible": report.get("eligible"),
            # deliberately incomplete — no verification flags
        }
        audit = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_board)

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
            evaluate_powerup_candidates(None, self.inventory)
        # inventory that is not PowerUpInventory returns early without raise (documented behaviour)
        report = evaluate_powerup_candidates(self.state, None)
        self.assertFalse(report.get("eligible", True))
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, "not-a-dict", {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["red", 123]])  # invalid cell type


if __name__ == "__main__":
    unittest.main()
