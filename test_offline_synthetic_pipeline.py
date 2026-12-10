"""Synthetic offline end-to-end pipeline regressions.

Pure in-memory chain of advisory modules. No private fixtures, no filesystem
side effects beyond temporary files if needed, and all safety/verification
flags remain false. Never enables gameplay taps.
"""

import unittest
from copy import deepcopy

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
from color_matcher import build_color_match_report
from decision_planner import plan_next_decision


def make_synthetic_state():
    board = [
        ["red", "red", None],
        ["blue", None, "blue"],
        [None, "green", "green"],
    ]
    shooters = {
        "s1": Shooter(id="s1", color="red", ammo=3, direction="up"),
        "s2": Shooter(id="s2", color="blue", ammo=2, direction="down"),
    }
    return GameState(board=board, shooters=shooters)


class OfflineSyntheticPipelineTests(unittest.TestCase):
    def test_accessibility_and_color_match_keep_safety_flags_false(self):
        state = make_synthetic_state()
        original_board = deepcopy(state.board)

        accessibility = audit_accessibility(state)
        self.assertFalse(accessibility.get("game_taps_enabled", False))
        self.assertFalse(accessibility.get("gameplay_verified", False))
        self.assertEqual(state.board, original_board)

        board_data = {
            "board": state.board,
            "raw_rgb": [
                [[255, 0, 0], [255, 0, 0], [0, 0, 0]],
                [[0, 0, 255], [0, 0, 0], [0, 0, 255]],
                [[0, 0, 0], [0, 255, 0], [0, 255, 0]],
            ],
        }
        shooter_data = {
            "visible_shooters": [
                {"id": "s1", "color": {"name": "red", "rgb": [255, 0, 0]}, "ammo": 3},
                {"id": "s2", "color": {"name": "blue", "rgb": [0, 0, 255]}, "ammo": 2},
            ]
        }
        color_report = build_color_match_report(board_data, shooter_data)
        self.assertFalse(color_report.get("gameplay_colour_mapping_verified", False))
        self.assertFalse(color_report.get("game_taps_enabled", False))
        self.assertFalse(color_report.get("confirmed_targets", False))

    def test_decision_planner_on_synthetic_state_keeps_flags_false(self):
        state = make_synthetic_state()
        original_board = deepcopy(state.board)

        # Empty reports are accepted and remain advisory.
        decision = plan_next_decision(state, planning_report={})
        self.assertIsInstance(decision, dict)
        self.assertFalse(decision.get("game_taps_enabled", False))
        self.assertFalse(decision.get("gameplay_verified", False))
        self.assertFalse(decision.get("actions_performed", False))
        self.assertEqual(state.board, original_board)

    def test_rejects_non_gamestate_before_any_work(self):
        with self.assertRaises(TypeError):
            audit_accessibility("not a state")
        with self.assertRaises(TypeError):
            plan_next_decision("not a state")

    def test_color_match_rejects_invalid_inputs_fail_closed(self):
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report("not a dict", {})
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report({}, "not a dict")


if __name__ == "__main__":
    unittest.main()
