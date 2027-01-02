import unittest
from game_state import GameState, Shooter


class GameStatePixelAtReportTests(unittest.TestCase):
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

    def test_pixel_at_report_in_bounds(self):
        report = self.state.pixel_at_report(0, 0)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], "blue")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_pixel_at_report_empty_cell(self):
        report = self.state.pixel_at_report(1, 1)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["gameplay_verified"])

    def test_pixel_at_report_out_of_bounds(self):
        report = self.state.pixel_at_report(-1, 0)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["result"])
        report2 = self.state.pixel_at_report(10, 10)
        self.assertTrue(report2["ok"])
        self.assertIsNone(report2["result"])

    def test_pixel_at_report_matches_underlying(self):
        for x, y in [(0, 0), (2, 2), (1, 1), (-1, 5)]:
            underlying = self.state.pixel_at(x, y)
            report = self.state.pixel_at_report(x, y)
            self.assertTrue(report["ok"])
            self.assertEqual(report["result"], underlying)

    def test_flags_always_false(self):
        report = self.state.pixel_at_report(0, 0)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_mutation(self):
        original = [row[:] for row in self.state.board]
        self.state.pixel_at_report(0, 0)
        self.assertEqual(self.state.board, original)

    def test_contract_preservation(self):
        # Underlying never raises for int coordinates
        self.assertEqual(self.state.pixel_at(0, 0), "blue")
        report = self.state.pixel_at_report(0, 0)
        self.assertEqual(report["result"], "blue")


if __name__ == "__main__":
    unittest.main()
