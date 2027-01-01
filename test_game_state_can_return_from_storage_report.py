import unittest
from game_state import GameState, Shooter


class GameStateCanReturnFromStorageReportTests(unittest.TestCase):
    def setUp(self):
        self.empty_conv = GameState(
            board=[[None]],
            shooters={},
            conveyor=[],
            storage=["S1", "S2"],
        )
        self.full_conv = GameState(
            board=[[None]],
            shooters={},
            conveyor=["A", "B", "C", "D", "E"],
            storage=["S1"],
        )
        self.partial_conv = GameState(
            board=[[None]],
            shooters={},
            conveyor=["A", "B"],
            storage=["S1", "S2", "S3"],
        )
        self.no_storage = GameState(
            board=[[None]],
            shooters={},
            conveyor=[],
            storage=[],
        )

    def test_can_return_when_in_storage_and_space(self):
        report = self.empty_conv.can_return_from_storage_report("S1")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_cannot_return_unknown_id(self):
        report = self.empty_conv.can_return_from_storage_report("missing")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_cannot_return_when_not_in_storage(self):
        report = self.empty_conv.can_return_from_storage_report("S3")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_cannot_return_when_conveyor_full(self):
        report = self.full_conv.can_return_from_storage_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_can_return_on_partial_conveyor(self):
        report = self.partial_conv.can_return_from_storage_report("S2")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])

    def test_cannot_return_from_empty_storage(self):
        report = self.no_storage.can_return_from_storage_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_matches_underlying(self):
        cases = [
            (self.empty_conv, "S1"),
            (self.empty_conv, "missing"),
            (self.full_conv, "S1"),
            (self.partial_conv, "S3"),
            (self.no_storage, "anything"),
        ]
        for state, sid in cases:
            underlying = state.can_return_from_storage(sid)
            report = state.can_return_from_storage_report(sid)
            self.assertTrue(report["ok"])
            self.assertEqual(report["result"], underlying)
            self.assertIsNone(report["error"])

    def test_flags_always_false(self):
        report = self.empty_conv.can_return_from_storage_report("S1")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_mutation(self):
        original_conveyor = list(self.partial_conv.conveyor)
        original_storage = list(self.partial_conv.storage)
        self.partial_conv.can_return_from_storage_report("S1")
        self.assertEqual(self.partial_conv.conveyor, original_conveyor)
        self.assertEqual(self.partial_conv.storage, original_storage)

    def test_contract_preservation(self):
        self.assertTrue(self.empty_conv.can_return_from_storage("S1"))
        report = self.empty_conv.can_return_from_storage_report("S1")
        self.assertEqual(report["result"], True)
        self.assertFalse(self.full_conv.can_return_from_storage("S1"))
        report2 = self.full_conv.can_return_from_storage_report("S1")
        self.assertEqual(report2["result"], False)


if __name__ == "__main__":
    unittest.main()
