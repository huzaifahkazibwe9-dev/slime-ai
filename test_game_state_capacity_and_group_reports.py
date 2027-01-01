import unittest
from game_state import GameState, Shooter


class GameStateCapacityAndGroupReportsTests(unittest.TestCase):
    def setUp(self):
        self.empty = GameState(board=[[None]], shooters={}, conveyor=[], storage=[])
        self.partial = GameState(
            board=[[None]],
            shooters={
                "A": Shooter("A", "red", 5, accessible=True),
                "B": Shooter("B", "blue", 3, accessible=False),
                "C": Shooter("C", "green", 2, accessible=True, bonded_ids=["D"]),
                "D": Shooter("D", "yellow", 1, accessible=True, bonded_ids=["C"]),
            },
            conveyor=["A", "X"],
            storage=["Y"],
        )
        self.full_conveyor = GameState(
            board=[[None]],
            shooters={"S": Shooter("S", "red", 1, accessible=True)},
            conveyor=["1", "2", "3", "4", "5"],
            storage=[],
        )
        self.full_storage = GameState(
            board=[[None]],
            shooters={"S": Shooter("S", "red", 1, accessible=True)},
            conveyor=[],
            storage=["1", "2", "3", "4", "5"],
        )
        self.oversized = GameState(
            board=[[None]],
            shooters={
                "A": Shooter("A", "red", 1, bonded_ids=["B"]),
                "B": Shooter("B", "blue", 1, bonded_ids=["A", "C"]),
                "C": Shooter("C", "green", 1, bonded_ids=["B", "D"]),
                "D": Shooter("D", "yellow", 1, bonded_ids=["C"]),
            },
        )

    def test_conveyor_free_empty(self):
        report = self.empty.conveyor_free_report()
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], 5)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_conveyor_free_partial(self):
        report = self.partial.conveyor_free_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 3)

    def test_conveyor_free_full(self):
        report = self.full_conveyor.conveyor_free_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)

    def test_storage_free_empty(self):
        report = self.empty.storage_free_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 5)

    def test_storage_free_partial(self):
        report = self.partial.storage_free_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 4)

    def test_storage_free_full(self):
        report = self.full_storage.storage_free_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)

    def test_active_circle_count(self):
        report = self.partial.active_circle_count_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 3)  # 2 conveyor + 1 storage
        empty_report = self.empty.active_circle_count_report()
        self.assertEqual(empty_report["result"], 0)

    def test_accessible_shooters_filters_correctly(self):
        report = self.partial.accessible_shooters_report()
        self.assertTrue(report["ok"])
        ids = sorted(s.id for s in report["result"])
        self.assertEqual(ids, ["A", "C", "D"])
        empty_report = self.empty.accessible_shooters_report()
        self.assertEqual(empty_report["result"], [])

    def test_bonded_group_pair(self):
        report = self.partial.bonded_group_report("C")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], ["C", "D"])
        report_d = self.partial.bonded_group_report("D")
        self.assertEqual(report_d["result"], ["C", "D"])

    def test_bonded_group_single(self):
        report = self.partial.bonded_group_report("A")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], ["A"])

    def test_bonded_group_unknown(self):
        report = self.partial.bonded_group_report("UNKNOWN")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], [])

    def test_bonded_group_oversized_returns_empty(self):
        report = self.oversized.bonded_group_report("A")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], [])

    def test_bonded_group_id_pair(self):
        report = self.partial.bonded_group_id_report("C")
        self.assertTrue(report["ok"])
        # No explicit group_id, so lex-smallest member
        self.assertEqual(report["result"], "C")

    def test_bonded_group_id_unknown(self):
        report = self.partial.bonded_group_id_report("UNKNOWN")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["result"])

    def test_safety_flags_always_false(self):
        for method in (
            self.partial.conveyor_free_report,
            self.partial.storage_free_report,
            self.partial.active_circle_count_report,
            self.partial.accessible_shooters_report,
        ):
            report = method()
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_no_mutation_on_reports(self):
        before_c = list(self.partial.conveyor)
        before_s = list(self.partial.storage)
        before_shooters = set(self.partial.shooters)
        self.partial.conveyor_free_report()
        self.partial.bonded_group_report("C")
        self.partial.accessible_shooters_report()
        self.assertEqual(self.partial.conveyor, before_c)
        self.assertEqual(self.partial.storage, before_s)
        self.assertEqual(set(self.partial.shooters), before_shooters)

    def test_contract_preservation(self):
        self.assertEqual(
            self.partial.conveyor_free_report()["result"],
            self.partial.conveyor_free,
        )
        self.assertEqual(
            self.partial.bonded_group_report("C")["result"],
            self.partial.bonded_group("C"),
        )


if __name__ == "__main__":
    unittest.main()
