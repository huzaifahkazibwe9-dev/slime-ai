#!/usr/bin/env python3
"""Additional edge-case regressions for decision_planner.plan_next_decision_report.

Fail-closed TypeError/ValueError on malformed inputs surface as ok=False.
Pure synthetic valid path returns structural result with explicit safety flags
and leaves inputs unmutated. Offline/advisory only. GAME_TAPS_ENABLED remains False.
"""

import copy
import unittest

from decision_planner import plan_next_decision_report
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


class DecisionPlannerReportEdgeCases(unittest.TestCase):
    def test_non_gamestate_returns_ok_false(self):
        for bad in (None, {}, [], "state", 1, True):
            with self.subTest(bad=bad):
                report = plan_next_decision_report(bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsNotNone(report["error"])
                self.assertIn("GameState", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_non_dict_reports_return_ok_false(self):
        state = _valid_state()
        for name in ("planning_report", "identity_audit", "candidate_report", "snapshot_report"):
            for bad in ([], "dict", 1, True):
                with self.subTest(name=name, bad=bad):
                    kwargs = {name: bad}
                    report = plan_next_decision_report(state, **kwargs)
                    self.assertFalse(report["ok"])
                    self.assertIsNone(report["result"])
                    self.assertIsNotNone(report["error"])
                    self.assertFalse(report["game_taps_enabled"])
                    self.assertFalse(report["live_execution_allowed"])
                    self.assertFalse(report["gameplay_verified"])

    def test_bad_powerup_inventory_returns_ok_false(self):
        state = _valid_state()
        for bad in ([], {}, "inv", 1, True):
            with self.subTest(bad=bad):
                report = plan_next_decision_report(state, powerup_inventory=bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsNotNone(report["error"])
                self.assertFalse(report["game_taps_enabled"])

    def test_valid_synthetic_path_returns_ok_true_unmutated(self):
        state = _valid_state()
        original_board = copy.deepcopy(state.board)
        original_shooters = copy.deepcopy(state.shooters)
        report = plan_next_decision_report(state)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("ordinary_move", report["result"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["actions_performed"])
        self.assertFalse(report["result"]["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Inputs unmutated
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters, original_shooters)

    def test_valid_with_empty_inventory(self):
        state = _valid_state()
        inv = PowerUpInventory()
        report = plan_next_decision_report(state, powerup_inventory=inv)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
