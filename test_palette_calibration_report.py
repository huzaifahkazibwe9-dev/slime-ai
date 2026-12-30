import unittest
import numpy as np

from palette_calibration import calibrate_palette, calibrate_palette_report


class TestCalibratePaletteReport(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "blue"],
            ["red", None],
        ]
        self.rgb = [
            [[200, 0, 0], [0, 0, 200]],
            [[210, 10, 10], [0, 0, 0]],
        ]
        self.shooters = [
            {
                "id": "s1",
                "color": {"name": "red", "rgb": [205, 5, 5]},
            }
        ]

    def test_valid_synthetic_success(self):
        report = calibrate_palette_report(self.board, self.rgb, self.shooters)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], list)
        self.assertGreater(len(report["result"]), 0)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_list_board(self):
        report = calibrate_palette_report("not a board", self.rgb, self.shooters)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("board must be", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_non_list_shooters(self):
        report = calibrate_palette_report(self.board, self.rgb, "not a list")
        self.assertFalse(report["ok"])
        self.assertIn("shooters must be a list", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_valueerror_ragged_board(self):
        ragged = [["red"], ["red", "blue"]]
        report = calibrate_palette_report(ragged, self.rgb, self.shooters)
        self.assertFalse(report["ok"])
        self.assertIn("rectangular", report["error"])

    def test_valueerror_bad_rgb_shape(self):
        bad_rgb = [[[200, 0, 0]]]
        report = calibrate_palette_report(self.board, bad_rgb, self.shooters)
        self.assertFalse(report["ok"])
        self.assertIn("shape", report["error"])

    def test_valueerror_invalid_colour(self):
        bad_board = [["red", True], ["red", None]]
        report = calibrate_palette_report(bad_board, self.rgb, self.shooters)
        self.assertFalse(report["ok"])
        self.assertIn("Invalid colour", report["error"])

    def test_valueerror_shooter_missing_rgb(self):
        bad_shooters = [{"id": "s1", "color": {"name": "red"}}]
        report = calibrate_palette_report(self.board, self.rgb, bad_shooters)
        self.assertFalse(report["ok"])
        self.assertIn("missing color.rgb", report["error"])

    def test_flags_on_error_and_no_mutation(self):
        original_board = [row[:] for row in self.board]
        original_rgb = [row[:] for row in self.rgb]
        original_shooters = [dict(s) for s in self.shooters]
        report = calibrate_palette_report(None, self.rgb, self.shooters)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertEqual(self.board, original_board)
        self.assertEqual(self.rgb, original_rgb)
        self.assertEqual(self.shooters, original_shooters)

    def test_empty_shooters_success(self):
        report = calibrate_palette_report(self.board, self.rgb, [])
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], [])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
