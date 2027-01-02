import unittest
from game_state import GameState, Shooter


class GameStateTransferFromStorageReportTests(unittest.TestCase):
    def setUp(self):
        self.empty = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=False),
            },
            conveyor=[],
            storage=[],
        )
        self.in_storage = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=False),
            },
            conveyor=[],
            storage=["S1"],
        )
        self.full_conveyor = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5, accessible=False),
            },
            conveyor=["A", "B", "C", "D", "E"],
            storage=["S1"],
        )
        self.unknown = GameState(
            board=[[None]],
            shooters={
                "S1": Shooter("S1", "red", 5),
            },
            conveyor=[],
            storage=["MISSING"],
        )

    def test_transfer_success(self):
        report = self.in_storage.transfer_from_storage_report("S1")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Mutation happened
        self.assertIn("S1", self.in_storage.conveyor)
        self.assertNotIn("S1", self.in_storage.storage)
        self.assertEqual(self.in_storage.shooters["S1"].rotation_progress, 0.0)

    def test_transfer_not_in_storage(self):
        report = self.empty.transfer_from_storage_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])
        self.assertEqual(self.empty.storage, [])
        self.assertEqual(self.empty.conveyor, [])

    def test_transfer_conveyor_full(self):
        report = self.full_conveyor.transfer_from_storage_report("S1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])
        self.assertIn("S1", self.full_conveyor.storage)
        self.assertEqual(len(self.full_conveyor.conveyor), 5)

    def test_transfer_unknown_id(self):
        report = self.in_storage.transfer_from_storage_report("UNKNOWN")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])

    def test_safety_flags_always_false(self):
        report = self.in_storage.transfer_from_storage_report("S1")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
