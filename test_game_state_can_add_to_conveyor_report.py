import unittest
from game_state import GameState, Shooter


class GameStateCanAddToConveyorReportTests(unittest.TestCase):
    def setUp(self):
        self.empty = GameState(
            board=[[None]],
            shooters={},
            conveyor=[],
            storage=[],
        )
        self.full = GameState(
            board=[[None]],
            shooters={},
            conveyor=["A", "B", "C", "D", "E"],
            storage=[],
        )
        self.partial = GameState(
            board=[[None]],
            shooters={},
            conveyor=["A", "B"],
            storage=[],
        )

    def test_can_add_default_on_empty(self):
        report = self.empty.can_add_to_conveyor_report()
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_can_add_five_on_empty(self):
        report = self.empty.can_add_to_conveyor_report(5)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])

    def test_cannot_add_six_on_empty(self):
        report = self.empty.can_add_to_conveyor_report(6)
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_cannot_add_zero_or_negative(self):
        for bad in (0, -1, -5):
            report = self.empty.can_add_to_conveyor_report(bad)
            self.assertTrue(report["ok"])
            self.assertFalse(report["result"])

    def test_full_conveyor_rejects(self):
        report = self.full.can_add_to_conveyor_report()
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])
        report2 = self.full.can_add_to_conveyor_report(1)
        self.assertFalse(report2["result"])

    def test_partial_accepts_up_to_free(self):
        report = self.partial.can_add_to_conveyor_report(3)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        report2 = self.partial.can_add_to_conveyor_report(4)
        self.assertFalse(report2["result"])

    def test_matches_underlying(self):
        for state in (self.empty, self.partial, self.full):
            for count in (1, 2, 3, 5, 0, -1):
                underlying = state.can_add_to_conveyor(count)
                report = state.can_add_to_conveyor_report(count)
                self.assertTrue(report["ok"])
                self.assertEqual(report["result"], underlying)
                self.assertIsNone(report["error"])

    def test_flags_always_false(self):
        report = self.empty.can_add_to_conveyor_report()
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_mutation(self):
        original_conveyor = list(self.partial.conveyor)
        original_storage = list(self.partial.storage)
        self.partial.can_add_to_conveyor_report(2)
        self.assertEqual(self.partial.conveyor, original_conveyor)
        self.assertEqual(self.partial.storage, original_storage)

    def test_contract_preservation(self):
        self.assertTrue(self.empty.can_add_to_conveyor(1))
        report = self.empty.can_add_to_conveyor_report(1)
        self.assertEqual(report["result"], True)


if __name__ == "__main__":
    unittest.main()
