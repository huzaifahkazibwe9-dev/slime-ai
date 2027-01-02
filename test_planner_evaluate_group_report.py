import unittest
from game_state import GameState, Shooter
from planner import evaluate_group, evaluate_group_report


class TestEvaluateGroupReport(unittest.TestCase):
    def setUp(self):
        self.state = GameState(
            board=[["red", "blue"], ["green", None]],
            level=39,
            shooters={
                "A": Shooter("A", "red", 20, accessible=True),
                "B": Shooter("B", "blue", 0, accessible=True),
                "C": Shooter("C", "green", 10, accessible=True),
            },
        )

    def test_success_matching_colours_and_ammo(self):
        report = evaluate_group_report(self.state, ["A", "C"])
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        # A: colour + ammo = 12; C: colour + ammo = 12; total 24
        self.assertEqual(report["result"], 24)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_success_no_ammo_bonus(self):
        report = evaluate_group_report(self.state, ["B"])
        self.assertTrue(report["ok"])
        # B matches blue, ammo == 0 so only +10
        self.assertEqual(report["result"], 10)

    def test_success_with_explicit_board_colours(self):
        report = evaluate_group_report(self.state, ["A"], board_colours={"red"})
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 12)

    def test_contract_preserved(self):
        direct = evaluate_group(self.state, ["A", "B"])
        report = evaluate_group_report(self.state, ["A", "B"])
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_fail_closed_missing_shooter(self):
        report = evaluate_group_report(self.state, ["MISSING"])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_fail_closed_non_iterable_group(self):
        report = evaluate_group_report(self.state, 123)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])

    def test_fail_closed_bad_state(self):
        report = evaluate_group_report(None, ["A"])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])

    def test_safety_flags_always_present(self):
        for group in (["A"], ["MISSING"], None):
            report = evaluate_group_report(self.state, group)
            for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
                self.assertIn(key, report)
                self.assertFalse(report[key])

    def test_no_mutation_of_inputs(self):
        board_before = [row[:] for row in self.state.board]
        shooters_before = set(self.state.shooters.keys())
        report = evaluate_group_report(self.state, ["A", "C"])
        self.assertEqual([row[:] for row in self.state.board], board_before)
        self.assertEqual(set(self.state.shooters.keys()), shooters_before)
        self.assertTrue(report["ok"])

    def test_empty_group_success(self):
        report = evaluate_group_report(self.state, [])
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)


if __name__ == "__main__":
    unittest.main()
