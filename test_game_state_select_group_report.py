import unittest
from game_state import GameState, Shooter


class GameStateSelectGroupReportTests(unittest.TestCase):
    def setUp(self):
        self.single = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=True),
            },
            conveyor=[],
            storage=[],
        )
        self.bonded = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=True, bonded_ids=["S2"]),
                "S2": Shooter("S2", "blue", 3, accessible=True, bonded_ids=["S1"]),
            },
            conveyor=[],
            storage=[],
        )
        self.inaccessible = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=False),
            },
            conveyor=[],
            storage=[],
        )
        self.full = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=True),
            },
            conveyor=["A", "B", "C", "D", "E"],
            storage=[],
        )

    def test_select_single_success(self):
        report = self.single.select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Mutation
        self.assertIn("S1", self.single.conveyor)
        self.assertFalse(self.single.shooters["S1"].accessible)

    def test_select_bonded_success(self):
        report = self.bonded.select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        self.assertIn("S1", self.bonded.conveyor)
        self.assertIn("S2", self.bonded.conveyor)
        self.assertFalse(self.bonded.shooters["S1"].accessible)
        self.assertFalse(self.bonded.shooters["S2"].accessible)

    def test_select_inaccessible_fails(self):
        report = self.inaccessible.select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])
        self.assertEqual(self.inaccessible.conveyor, [])
        self.assertFalse(self.inaccessible.shooters["S1"].accessible)  # remains False

    def test_select_full_conveyor_fails(self):
        report = self.full.select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])
        self.assertEqual(len(self.full.conveyor), 5)
        self.assertTrue(self.full.shooters["S1"].accessible)

    def test_select_unknown_fails(self):
        report = self.single.select_group_report("UNKNOWN")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_safety_flags_always_false(self):
        report = self.single.select_group_report("S1")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
