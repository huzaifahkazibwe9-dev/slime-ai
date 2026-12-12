#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for powerup_planner.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState
from occupancy_mask import build_occupancy_mask
from powerup_planner import evaluate_powerup_candidates
from powerups import PowerUpInventory
import main


class PowerUpPlannerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState(
            board=[
                ["red", "red", None],
                ["blue", None, "blue"],
                [None, "green", "green"],
            ]
        )
        self.inventory = PowerUpInventory(
            gold=50,
            prices={"angel_slime": 10, "dragon_roar": 15, "magic_glove": 20, "extra_tray": 5},
            charges={"angel_slime": 1, "dragon_roar": 0, "magic_glove": 1},
        )

    def test_synthetic_powerup_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with powerup_planner.evaluate_powerup_candidates
        chained to occupancy_mask on pure in-memory synthetic GameState and inventory.
        Confirms advisory report with game_action_performed remaining false,
        state_unchanged/inventory_unchanged True, inputs not mutated, occupancy provisional,
        and fail-closed TypeError on invalid data. No private fixtures. Offline/advisory only.
        """
        state_copy = copy.deepcopy(self.state)
        inventory_copy = copy.deepcopy(self.inventory)

        report = evaluate_powerup_candidates(self.state, self.inventory)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["eligible"])
        self.assertFalse(report["game_action_performed"])
        self.assertTrue(report["state_unchanged"])
        self.assertTrue(report["inventory_unchanged"])
        self.assertIn("candidates", report)
        self.assertIn("board_colour_counts", report)
        # Inputs not mutated
        self.assertEqual(self.state.board, state_copy.board)
        self.assertEqual(self.inventory.gold, inventory_copy.gold)
        self.assertEqual(self.inventory.charges, inventory_copy.charges)

        # Chain to occupancy_mask
        occupancy_board = [["red", None], [None, "blue"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Fail-closed checks
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates("not-a-state", self.inventory)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(None, self.inventory)
        # Non-PowerUpInventory returns ineligible rather than raising
        bad_inv_report = evaluate_powerup_candidates(self.state, "not-an-inventory")
        self.assertFalse(bad_inv_report["eligible"])
        self.assertEqual(bad_inv_report["reason"], "INVALID_RESOURCE_STATE")
        self.assertFalse(bad_inv_report["game_action_performed"])

        # Invalid board on a GameState raises TypeError
        bad_state = GameState(board=[["red"]])
        bad_state.board = "not-a-list"
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(bad_state, self.inventory)

        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_action_performed", True))
        # No live flags claimed
        self.assertFalse(report.get("live_execution_allowed", False))
        self.assertFalse(report.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
