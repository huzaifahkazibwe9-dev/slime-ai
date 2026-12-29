import unittest
from game_state import GameState, Shooter


class TestGameStateValidateReport(unittest.TestCase):
    def test_valid_state_report(self):
        state = GameState(
            board=[["red", None], ["blue", "green"]],
            shooters={"S1": Shooter("S1", "red", 5)},
            conveyor=["S1"],
            storage=[],
        )
        report = state.validate_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], [])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_invalid_board_report(self):
        state = GameState(
            board=[["red", 123], ["blue", None]],  # invalid cell
            shooters={"S1": Shooter("S1", "red", 5)},
            conveyor=["S1"],
            storage=[],
        )
        report = state.validate_report()
        self.assertFalse(report["ok"])
        self.assertTrue(any("Invalid board colour label" in e for e in report["errors"]))
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_board_report(self):
        state = GameState(
            board=[],
            shooters={"S1": Shooter("S1", "red", 5)},
            conveyor=["S1"],
            storage=[],
        )
        report = state.validate_report()
        self.assertFalse(report["ok"])
        self.assertIn("Board is empty", report["errors"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_flags_always_present(self):
        state = GameState(board=[[None]], shooters={})
        report = state.validate_report()
        for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
            self.assertIn(key, report)
            self.assertIs(report[key], False)


if __name__ == "__main__":
    unittest.main()
