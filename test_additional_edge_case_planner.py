import unittest
from copy import deepcopy

from game_state import GameState, Shooter
from planner import plan_next_move, available_groups


class PlannerEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", None, "blue"],
            [None, "green", None],
            ["blue", "red", None],
        ]
        self.shooters = {
            "S1": Shooter("S1", "red", 5, accessible=True, bonded_ids=["S2"]),
            "S2": Shooter("S2", "blue", 3, accessible=True, bonded_ids=["S1"]),
        }
        self.state = GameState(
            board=self.board,
            shooters=self.shooters,
            conveyor=[],
            storage=[],
            level=1,
        )
        self.state.snapshot_id = "snap-edge"
        self.state.shooter_capture_provenance_verified = True

    def test_plan_next_move_non_gamestate_raises_typeerror(self):
        with self.assertRaises(TypeError):
            plan_next_move("not-a-state")
        with self.assertRaises(TypeError):
            plan_next_move(None)
        with self.assertRaises(TypeError):
            plan_next_move({})

    def test_plan_next_move_non_dict_reports_raise_typeerror(self):
        with self.assertRaises(TypeError):
            plan_next_move(self.state, planning_report="bad")
        with self.assertRaises(TypeError):
            plan_next_move(self.state, identity_audit=[])
        with self.assertRaises(TypeError):
            plan_next_move(self.state, candidate_report=42)
        with self.assertRaises(TypeError):
            plan_next_move(self.state, snapshot_report=True)

    def test_plan_next_move_invalid_gamestate_content_returns_none_without_mutation(self):
        bad = GameState(board=[], shooters={})
        original = deepcopy(bad)
        result = plan_next_move(bad)
        self.assertIsNone(result)
        self.assertEqual(bad.board, original.board)
        self.assertEqual(bad.shooters, original.shooters)

    def test_plan_next_move_valid_synthetic_leaves_state_unmutated_and_no_verification_claims(self):
        original = deepcopy(self.state)
        # Minimal evidence that should still fail closed on incomplete verification
        result = plan_next_move(self.state)
        self.assertIsNone(result)
        self.assertEqual(self.state.board, original.board)
        self.assertEqual(self.state.conveyor, original.conveyor)
        self.assertEqual(
            {k: v.ammo for k, v in self.state.shooters.items()},
            {k: v.ammo for k, v in original.shooters.items()},
        )
        # No module-level or result flag claims verification
        self.assertFalse(getattr(self.state, "gameplay_verified", False))
        self.assertFalse(getattr(self.state, "live_execution_allowed", False))

    def test_available_groups_on_empty_or_invalid_state_yields_nothing_without_mutation(self):
        empty = GameState(board=[[None]], shooters={})
        original = deepcopy(empty)
        groups = list(available_groups(empty))
        self.assertEqual(groups, [])
        self.assertEqual(empty.board, original.board)

        # Rugged board should not crash
        rugged = GameState(board=[["red"], ["blue", "green"]], shooters={})
        groups = list(available_groups(rugged))
        self.assertEqual(groups, [])

    def test_available_groups_whitespace_or_none_bonded_ids_handled_safely(self):
        s = Shooter("S1", "red", 1, accessible=True, bonded_ids=["  ", None])
        state = GameState(board=[["red"]], shooters={"S1": s})
        state.shooter_capture_provenance_verified = True
        groups = list(available_groups(state))
        # Should not raise; groups may be empty due to invalid bonds
        self.assertIsInstance(groups, list)


if __name__ == "__main__":
    unittest.main()
