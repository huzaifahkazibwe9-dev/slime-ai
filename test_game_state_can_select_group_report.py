import unittest
from game_state import GameState, Shooter


class GameStateCanSelectGroupReportTests(unittest.TestCase):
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
        self.on_conveyor = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=True),
            },
            conveyor=["S1"],
            storage=[],
        )
        self.full_conveyor = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=True),
            },
            conveyor=["A", "B", "C", "D", "E"],
            storage=[],
        )
        self.partial_conveyor = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=True, bonded_ids=["S2"]),
                "S2": Shooter("S2", "blue", 3, accessible=True, bonded_ids=["S1"]),
            },
            conveyor=["X", "Y", "Z"],
            storage=[],
        )

    def test_can_select_single_accessible(self):
        report = self.single.can_select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_can_select_bonded_pair(self):
        report = self.bonded.can_select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        report2 = self.bonded.can_select_group_report("S2")
        self.assertTrue(report2["result"])

    def test_cannot_select_inaccessible(self):
        report = self.inaccessible.can_select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_cannot_select_already_on_conveyor(self):
        report = self.on_conveyor.can_select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_cannot_select_when_conveyor_full(self):
        report = self.full_conveyor.can_select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_cannot_select_bonded_when_insufficient_slots(self):
        # 3 free slots, bonded pair needs 2; should succeed
        report = self.partial_conveyor.can_select_group_report("S1")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        # Fill one more so only 2 free remain? Wait, 5-3=2 free, pair needs 2, ok.
        # Make it full enough
        self.partial_conveyor.conveyor.append("W")
        report2 = self.partial_conveyor.can_select_group_report("S1")
        self.assertFalse(report2["result"])

    def test_unknown_id_returns_false(self):
        report = self.single.can_select_group_report("missing")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_matches_underlying(self):
        cases = [
            (self.single, "S1"),
            (self.bonded, "S2"),
            (self.inaccessible, "S1"),
            (self.on_conveyor, "S1"),
            (self.full_conveyor, "S1"),
            (self.single, "unknown"),
        ]
        for state, sid in cases:
            underlying = state.can_select_group(sid)
            report = state.can_select_group_report(sid)
            self.assertTrue(report["ok"])
            self.assertEqual(report["result"], underlying)
            self.assertIsNone(report["error"])

    def test_flags_always_false(self):
        report = self.single.can_select_group_report("S1")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_mutation(self):
        original_conveyor = list(self.bonded.conveyor)
        original_accessible = self.bonded.shooters["S1"].accessible
        self.bonded.can_select_group_report("S1")
        self.assertEqual(self.bonded.conveyor, original_conveyor)
        self.assertEqual(self.bonded.shooters["S1"].accessible, original_accessible)

    def test_contract_preservation(self):
        self.assertTrue(self.single.can_select_group("S1"))
        report = self.single.can_select_group_report("S1")
        self.assertEqual(report["result"], True)
        self.assertFalse(self.inaccessible.can_select_group("S1"))
        report2 = self.inaccessible.can_select_group_report("S1")
        self.assertEqual(report2["result"], False)


if __name__ == "__main__":
    unittest.main()
