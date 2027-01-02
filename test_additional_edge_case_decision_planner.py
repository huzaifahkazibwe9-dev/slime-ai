#!/usr/bin/env python3
"""Additional edge-case regressions for decision_planner.plan_next_decision.

Fail-closed TypeError on non-GameState, non-dict optional reports,
non-PowerUpInventory inventory, non-list hidden_board_circles,
and non-int observed_extra_slots.
Pure synthetic valid path leaves inputs unmutated with
gameplay_verified=False / game_taps_enabled=False / actions_performed=False.
GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from game_state import GameState, Shooter, LifeState
from powerups import PowerUpInventory


def _valid_state():
    shooter = Shooter(id="s1", color="red", ammo=5, direction="up", accessible=True)
    return GameState(
        board=[["red", None], [None, "blue"]],
        shooters={"s1": shooter},
        conveyor=[],
        storage=[],
        lives=LifeState(lives=3, last_regeneration=0.0),
    )


class DecisionPlannerAdditionalEdgeCases(unittest.TestCase):
    def test_non_gamestate_raises(self):
        for bad in (None, {}, [], "state", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    plan_next_decision(bad)

    def test_non_dict_reports_raise(self):
        state = _valid_state()
        for name in ("planning_report", "identity_audit", "candidate_report", "snapshot_report"):
            for bad in ([], "dict", 1, True):
                with self.subTest(name=name, bad=bad):
                    kwargs = {name: bad}
                    with self.assertRaises(TypeError):
                        plan_next_decision(state, **kwargs)

    def test_bad_powerup_inventory_raises(self):
        state = _valid_state()
        for bad in ([], {}, "inv", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    plan_next_decision(state, powerup_inventory=bad)

    def test_bad_hidden_board_circles_raises(self):
        state = _valid_state()
        inv = PowerUpInventory()
        for bad in ({}, "list", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    plan_next_decision(state, powerup_inventory=inv, hidden_board_circles=bad)

    def test_bad_observed_extra_slots_raises(self):
        state = _valid_state()
        inv = PowerUpInventory()
        for bad in ([], {}, "1", 1.5, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    plan_next_decision(state, powerup_inventory=inv, observed_extra_slots=bad)

    def test_valid_synthetic_path_unmutated_and_advisory(self):
        state = _valid_state()
        original_board = copy.deepcopy(state.board)
        original_shooters = copy.deepcopy(state.shooters)
        inv = PowerUpInventory()
        result = plan_next_decision(state, powerup_inventory=inv)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertTrue(result["ordinary_move_evidence_gated"])
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters, original_shooters)
        # GAME_TAPS_ENABLED remains False
        import game_state
        self.assertFalse(getattr(game_state, "GAME_TAPS_ENABLED", False))


if __name__ == "__main__":
    unittest.main()
