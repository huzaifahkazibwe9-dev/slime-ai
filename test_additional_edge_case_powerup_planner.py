#!/usr/bin/env python3
"""Additional edge-case regressions for powerup_planner.

Fail-closed TypeError on non-GameState, non-PowerUpInventory inventory,
non-list hidden_board_circles, and non-int/bool observed_extra_slots.
Invalid inventory content (validate() errors) remains a soft advisory failure.
Pure synthetic valid path leaves inputs unmutated with
game_action_performed=False, gameplay_verified=False, game_taps_enabled=False,
and live_execution_allowed=False. GAME_TAPS_ENABLED remains False.
Offline/advisory only. No private fixtures. No gameplay taps enabled.
"""

import copy
import unittest

from game_state import GameState, Shooter, LifeState
from powerup_planner import evaluate_powerup_candidates, score_powerup_candidates
from powerups import PowerUpInventory
import main


def _valid_state():
    shooter = Shooter(id="s1", color="red", ammo=5, direction="up", accessible=True)
    return GameState(
        board=[["red", None], [None, "blue"]],
        shooters={"s1": shooter},
        conveyor=[],
        storage=[],
        lives=LifeState(lives=3, last_regeneration=0.0),
    )


class PowerUpPlannerAdditionalEdgeCases(unittest.TestCase):
    def test_non_gamestate_raises(self):
        inv = PowerUpInventory()
        for bad in (None, {}, [], "state", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    evaluate_powerup_candidates(bad, inv)
                with self.assertRaises(TypeError):
                    score_powerup_candidates(bad, inv, {"eligible": True, "candidates": []})

    def test_bad_inventory_type_raises(self):
        state = _valid_state()
        for bad in (None, [], {}, "inv", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    evaluate_powerup_candidates(state, bad)
                with self.assertRaises(TypeError):
                    score_powerup_candidates(state, bad, {"eligible": True, "candidates": []})

    def test_bad_hidden_board_circles_raises(self):
        state = _valid_state()
        inv = PowerUpInventory()
        for bad in ({}, "list", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    evaluate_powerup_candidates(state, inv, hidden_board_circles=bad)

    def test_bad_observed_extra_slots_raises(self):
        state = _valid_state()
        inv = PowerUpInventory()
        for bad in ([], {}, "1", 1.5, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    evaluate_powerup_candidates(state, inv, observed_extra_slots=bad)

    def test_invalid_inventory_content_soft_fails(self):
        state = _valid_state()
        inv = PowerUpInventory(gold=-1)  # validate() will fail
        result = evaluate_powerup_candidates(state, inv)
        self.assertFalse(result.get("eligible", True))
        self.assertEqual(result.get("reason"), "INVALID_RESOURCE_STATE")
        self.assertFalse(result.get("game_action_performed", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("live_execution_allowed", True))

    def test_valid_synthetic_path_unmutated_and_advisory(self):
        state = _valid_state()
        original_board = copy.deepcopy(state.board)
        original_shooters = {k: copy.deepcopy(v) for k, v in state.shooters.items()}
        inv = PowerUpInventory(gold=50, prices={"angel_slime": 10}, charges={"angel_slime": 1})
        original_gold = inv.gold
        result = evaluate_powerup_candidates(state, inv)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_action_performed", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        # Inputs not mutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(inv.gold, original_gold)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
