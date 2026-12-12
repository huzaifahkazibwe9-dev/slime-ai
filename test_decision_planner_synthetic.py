import unittest
import copy
from unittest.mock import patch

from decision_planner import plan_next_decision
from game_state import GameState
from powerups import PowerUpInventory


class DecisionPlannerSyntheticTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "blue"],
            ["red", None],
        ]
        self.state = GameState(board=copy.deepcopy(self.board))

    def test_safety_flags_always_false_on_valid_path(self):
        result = plan_next_decision(self.state)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertTrue(result["ordinary_move_evidence_gated"])

    def test_safety_flags_false_with_powerup_inventory(self):
        inventory = PowerUpInventory(gold=100, prices={"dragon_roar": 10}, charges={"dragon_roar": 1})
        result = plan_next_decision(self.state, powerup_inventory=inventory)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertIsNotNone(result["powerup_advice"])

    def test_state_not_mutated(self):
        original_board = copy.deepcopy(self.state.board)
        plan_next_decision(self.state)
        self.assertEqual(self.state.board, original_board)

    def test_state_not_mutated_with_reports(self):
        original_board = copy.deepcopy(self.state.board)
        reports = {
            "planning_report": {"ok": True},
            "identity_audit": {"ok": True},
            "candidate_report": {"ok": True},
            "snapshot_report": {"ok": True},
        }
        plan_next_decision(self.state, **reports)
        self.assertEqual(self.state.board, original_board)
        for value in reports.values():
            self.assertEqual(value, {"ok": True})

    def test_rejects_non_dict_reports_with_type_error(self):
        bad_values = ["string", 42, [], True, 1.5]
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    plan_next_decision(self.state, planning_report=bad)
                with self.assertRaises(TypeError):
                    plan_next_decision(self.state, identity_audit=bad)
                with self.assertRaises(TypeError):
                    plan_next_decision(self.state, candidate_report=bad)
                with self.assertRaises(TypeError):
                    plan_next_decision(self.state, snapshot_report=bad)

    def test_accepts_none_and_empty_dict_reports(self):
        with patch("decision_planner.plan_next_move", return_value=None):
            result = plan_next_decision(
                self.state,
                planning_report={},
                identity_audit={},
                candidate_report={},
                snapshot_report={},
            )
        self.assertFalse(result["game_taps_enabled"])
        self.assertIsNone(result["powerup_advice"])

    def test_invalid_powerup_inventory_keeps_safety_flags_false(self):
        invalid = PowerUpInventory(gold=True)
        with patch("decision_planner.plan_next_move", return_value=None):
            result = plan_next_decision(self.state, powerup_inventory=invalid)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertFalse(result["powerup_advice"]["eligible"])

    def test_non_gamestate_raises_before_any_work(self):
        with self.assertRaises(TypeError):
            plan_next_decision(None)
        with self.assertRaises(TypeError):
            plan_next_decision("not-state")
        with self.assertRaises(TypeError):
            plan_next_decision({"board": self.board})


if __name__ == "__main__":
    unittest.main()
