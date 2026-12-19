#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining powerup_planner.evaluate_powerup_candidates
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
power-up evaluation remains advisory (game_action_performed, inventory_unchanged
and state_unchanged remain False/True as appropriate; no purchases or gameplay
actions), readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from powerup_planner import evaluate_powerup_candidates
from powerups import PowerUpInventory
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
        id="synth-powerup-1",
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


def _make_synthetic_inventory():
    """Minimal valid PowerUpInventory with known gold and charges."""
    inv = PowerUpInventory(
        gold=100,
        prices={"extra_tray": 50, "magic_glove": 30},
        charges={"extra_tray": 1, "angel_slime": 0},
        extra_tray_slots=2,
    )
    return inv


class PowerupPlannerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.inventory = _make_synthetic_inventory()
        self.original_inventory = copy.deepcopy(self.inventory)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain power-up evaluation -> readiness -> occupancy on pure synthetic data."""
        # 1. Power-up evaluation remains advisory
        result = evaluate_powerup_candidates(self.state, self.inventory)
        self.assertIsInstance(result, dict)
        self.assertTrue(result["eligible"])
        self.assertFalse(result["game_action_performed"])
        self.assertTrue(result["inventory_unchanged"])
        self.assertTrue(result["state_unchanged"])
        self.assertIn("candidates", result)
        self.assertIsInstance(result["candidates"], list)

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.inventory.gold, self.original_inventory.gold)
        self.assertEqual(self.inventory.charges, self.original_inventory.charges)

        # 2. Chain to diagnostic readiness (empty evidence dicts)
        readiness = assess(
            self.state,
            {},  # audit
            {},  # calibration
            {},  # identity
            {},  # firing
        )
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertIn("mask", occupancy)

        # Occupancy input not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail closed before side effects on bad inputs."""
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(None, self.inventory)
        result = evaluate_powerup_candidates(self.state, None)
        self.assertFalse(result["eligible"])
        self.assertEqual(result["reason"], "INVALID_RESOURCE_STATE")
        self.assertFalse(result["game_action_performed"])
        with self.assertRaises(TypeError):
            assess(None, {}, {}, {}, {})
        with self.assertRaises(TypeError):
            build_occupancy_mask(None)
        with self.assertRaises(ValueError):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
