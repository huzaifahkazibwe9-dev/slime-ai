#!/usr/bin/env python3
"""Synthetic offline advisory chain: power-up evaluation to sequential firing to occupancy.

Chains powerup_planner.evaluate_powerup_candidates to sequential_firing_simulator.simulate_sequence
and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data.
Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional
(verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.

No private fixtures. Offline/advisory only. No gameplay taps.
"""

import copy
import unittest

from game_state import GameState
from occupancy_mask import build_occupancy_mask
from powerup_planner import evaluate_powerup_candidates
from powerups import PowerUpInventory
from sequential_firing_simulator import simulate_sequence
import main


class PowerUpSequentialOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            ["blue", None, "blue"],
            [None, "green", "green"],
        ]
        self.state = GameState(board=copy.deepcopy(self.board))
        self.inventory = PowerUpInventory(
            gold=40,
            prices={"angel_slime": 8, "dragon_roar": 12, "magic_glove": 15, "extra_tray": 4},
            charges={"angel_slime": 1, "dragon_roar": 1, "magic_glove": 0},
        )
        self.shooters = [
            {
                "id": "red_1",
                "direction": "top_down",
                "lane": 0,
                "colour": "red",
                "ammo": 2,
            }
        ]
        self.original_board = copy.deepcopy(self.board)
        self.original_state_board = copy.deepcopy(self.state.board)
        self.original_inventory = copy.deepcopy(self.inventory)

    def test_synthetic_powerup_sequential_occupancy_chain(self):
        """Chain evaluate_powerup_candidates to simulate_sequence to occupancy_mask.
        Confirms advisory outputs, no mutation of inputs, provisional occupancy,
        GAME_TAPS_ENABLED remains False.
        """
        report = evaluate_powerup_candidates(self.state, self.inventory)
        self.assertIsInstance(report, dict)
        self.assertTrue(report.get("eligible", False))
        self.assertFalse(report.get("game_action_performed", True))
        self.assertTrue(report.get("state_unchanged", False))
        self.assertTrue(report.get("inventory_unchanged", False))

        # Inputs not mutated by power-up evaluation
        self.assertEqual(self.state.board, self.original_state_board)
        self.assertEqual(self.inventory.gold, self.original_inventory.gold)

        sim_result = simulate_sequence(self.board, self.shooters)
        self.assertIsInstance(sim_result, dict)
        self.assertFalse(sim_result.get("gameplay_actions_performed", True))
        self.assertTrue(sim_result.get("original_board_unchanged", False))
        self.assertGreaterEqual(sim_result.get("total_shots_used", 0), 0)
        self.assertIn("final_board", sim_result)

        # Original board not mutated by simulation
        self.assertEqual(self.board, self.original_board)

        occupancy = build_occupancy_mask(sim_result["final_board"])
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            evaluate_powerup_candidates(None, self.inventory)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_powerup_candidates("not-state", self.inventory)
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(None, self.shooters)
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(self.board, "not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["red", 1]])  # invalid cell type

    def test_game_taps_remain_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
