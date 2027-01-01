import unittest
from game_state import GameState, Shooter


class GameStateRemainingPixelsReportTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState(
            board=[
                ["blue", "blue", "red"],
                ["blue", None, "red"],
                ["green", "green", "red"],
            ],
            shooters={
                "R1": Shooter("R1", "red", 20, "up", accessible=True)
            },
            conveyor=["R1"],
            level=39,
        )

    def test_remaining_pixels_report_returns_count(self):
        report = self.state.remaining_pixels_report()
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], 8)  # 9 cells - 1 None
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_board(self):
        empty = GameState(board=[], shooters={}, conveyor=[], level=1)
        report = empty.remaining_pixels_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)
        self.assertFalse(report["gameplay_verified"])

    def test_all_none_board(self):
        state = GameState(
            board=[[None, None], [None, None]],
            shooters={},
            conveyor=[],
            level=1,
        )
        report = state.remaining_pixels_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 0)

    def test_flags_present(self):
        report = self.state.remaining_pixels_report()
        self.assertIn("game_taps_enabled", report)
        self.assertIn("live_execution_allowed", report)
        self.assertIn("gameplay_verified", report)
        self.assertFalse(report["game_taps_enabled"])

    def test_underlying_property_preserved(self):
        direct = self.state.remaining_pixels
        report = self.state.remaining_pixels_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_single_pixel(self):
        state = GameState(
            board=[[None, "red"]],
            shooters={},
            conveyor=[],
            level=1,
        )
        report = state.remaining_pixels_report()
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], 1)
        self.assertFalse(report["live_execution_allowed"])


if __name__ == "__main__":
    unittest.main()
