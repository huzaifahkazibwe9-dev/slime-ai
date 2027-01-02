import unittest
from game_state import GameState, Shooter
from planner import available_groups, available_groups_report


class TestAvailableGroupsReport(unittest.TestCase):
    def setUp(self):
        self.state = GameState(
            board=[["red", "blue"], ["green", None]],
            level=39,
            shooters={
                "A": Shooter("A", "red", 20, accessible=True),
                "B": Shooter("B", "blue", 0, accessible=True),
                "C": Shooter("C", "green", 10, accessible=False),
            },
        )

    def test_success_accessible_singles(self):
        report = available_groups_report(self.state)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        # A and B are accessible and selectable; C is not accessible
        self.assertEqual(sorted(report["result"]), [("A",), ("B",)])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_contract_preserved(self):
        direct = list(available_groups(self.state))
        report = available_groups_report(self.state)
        self.assertTrue(report["ok"])
        self.assertEqual(sorted(report["result"]), sorted(direct))

    def test_bonded_group(self):
        # Mutual bond between A and B
        self.state.shooters["A"].bonded_ids = ["B"]
        self.state.shooters["B"].bonded_ids = ["A"]
        report = available_groups_report(self.state)
        self.assertTrue(report["ok"])
        # bonded_group returns sorted; available_groups yields the ordered tuple from bonded_group
        self.assertEqual(len(report["result"]), 1)
        self.assertEqual(sorted(report["result"][0]), ["A", "B"])

    def test_fail_closed_none_state(self):
        report = available_groups_report(None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_fail_closed_missing_shooters(self):
        bad = GameState(board=[[None]], shooters={})
        # Empty is fine, but we can still call; or force attribute error via non-GameState
        report = available_groups_report(object())
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])

    def test_safety_flags_always_present(self):
        for state in (self.state, None, object()):
            report = available_groups_report(state)
            for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
                self.assertIn(key, report)
                self.assertFalse(report[key])

    def test_no_mutation_of_inputs(self):
        accessible_before = {s.id for s in self.state.accessible_shooters()}
        conveyor_before = list(self.state.conveyor)
        report = available_groups_report(self.state)
        self.assertEqual({s.id for s in self.state.accessible_shooters()}, accessible_before)
        self.assertEqual(list(self.state.conveyor), conveyor_before)
        self.assertTrue(report["ok"])

    def test_empty_accessible_success(self):
        self.state.shooters["A"].accessible = False
        self.state.shooters["B"].accessible = False
        report = available_groups_report(self.state)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], [])

    def test_conveyor_full_excludes_group(self):
        # Fill conveyor so can_add_to_conveyor fails for size 1
        from game_state import CONVEYOR_LIMIT
        self.state.conveyor = ["dummy"] * CONVEYOR_LIMIT
        report = available_groups_report(self.state)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], [])


if __name__ == "__main__":
    unittest.main()
