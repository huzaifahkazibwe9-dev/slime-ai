#!/usr/bin/env python3
"""Additional edge-case regressions for palette_calibration.calibrate_palette.

Ensures fail-closed TypeError/ValueError on malformed board, rgb, and shooter inputs.
Remains pure advisory. No private fixtures. GAME_TAPS_ENABLED stays False.
"""

import unittest
import numpy as np

from palette_calibration import calibrate_palette


class PaletteCalibrationAdditionalEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid_board = [["red", "blue"], ["red", "cyan"]]
        self.valid_rgb = [
            [[200, 20, 20], [20, 20, 200]],
            [[200, 20, 20], [20, 200, 200]],
        ]
        self.valid_shooters = [
            {"id": "s1", "color": {"name": "red", "rgb": [210, 30, 30]}},
        ]

    def test_rejects_non_list_board(self):
        for bad in (None, "board", 42, {}, (["red"],)):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    calibrate_palette(bad, self.valid_rgb, self.valid_shooters)

    def test_rejects_empty_board(self):
        with self.assertRaises(TypeError):
            calibrate_palette([], self.valid_rgb, self.valid_shooters)

    def test_rejects_non_rectangular_board(self):
        ragged = [["red", "blue"], ["red"]]
        with self.assertRaises(ValueError):
            calibrate_palette(ragged, self.valid_rgb, self.valid_shooters)

    def test_rejects_non_list_shooters(self):
        for bad in (None, "shooters", 42, {}):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    calibrate_palette(self.valid_board, self.valid_rgb, bad)

    def test_rejects_non_dict_shooter(self):
        bad_shooters = [None, "not-dict", 1, []]
        for bad in bad_shooters:
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    calibrate_palette(self.valid_board, self.valid_rgb, [bad])

    def test_rejects_shooter_missing_color_rgb(self):
        incomplete = [{"id": "s1", "color": {"name": "red"}}]
        with self.assertRaises(ValueError):
            calibrate_palette(self.valid_board, self.valid_rgb, incomplete)

    def test_rejects_wrong_rgb_shape(self):
        # Wrong height
        bad_rgb = [[[200, 20, 20]]]
        with self.assertRaises(ValueError):
            calibrate_palette(self.valid_board, bad_rgb, self.valid_shooters)
        # Wrong channels
        bad_rgb2 = [[[200, 20], [20, 200]], [[200, 20], [20, 200]]]
        with self.assertRaises(ValueError):
            calibrate_palette(self.valid_board, bad_rgb2, self.valid_shooters)

    def test_rejects_invalid_shooter_rgb_shape(self):
        bad = [{"id": "s1", "color": {"name": "red", "rgb": [210, 30]}}]
        with self.assertRaises(ValueError):
            calibrate_palette(self.valid_board, self.valid_rgb, bad)
        bad2 = [{"id": "s1", "color": {"name": "red", "rgb": [210, 30, 30, 0]}}]
        with self.assertRaises(ValueError):
            calibrate_palette(self.valid_board, self.valid_rgb, bad2)

    def test_valid_call_returns_advisory_report(self):
        reports = calibrate_palette(self.valid_board, self.valid_rgb, self.valid_shooters)
        self.assertEqual(len(reports), 1)
        report = reports[0]
        self.assertEqual(report["shooter_id"], "s1")
        self.assertTrue(report["provisional"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertIsInstance(report["nearest"], list)
        # Inputs not mutated
        self.assertEqual(self.valid_board[0][0], "red")
        self.assertEqual(self.valid_shooters[0]["color"]["rgb"][0], 210)

    def test_empty_shooters_returns_empty_list(self):
        reports = calibrate_palette(self.valid_board, self.valid_rgb, [])
        self.assertEqual(reports, [])

    def test_numpy_rgb_accepted(self):
        rgb_arr = np.array(self.valid_rgb, dtype=float)
        reports = calibrate_palette(self.valid_board, rgb_arr, self.valid_shooters)
        self.assertEqual(len(reports), 1)
        self.assertFalse(reports[0]["game_taps_enabled"])


        for bad in ("", "   ", "\t", True, 42, ["red"]):
            board = [["red", bad], ["blue", "red"]]
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    calibrate_palette(board, self.valid_rgb, self.valid_shooters)

        board = [["red", None], [None, "blue"]]
        reports = calibrate_palette(board, self.valid_rgb, self.valid_shooters)
        self.assertEqual(len(reports), 1)
        self.assertFalse(reports[0]["game_taps_enabled"])
        self.assertFalse(reports[0]["gameplay_verified"])



    def test_rejects_whitespace_and_empty_colour_labels(self):
        for bad in ("", "   ", "	", True, 42, ["red"]):
            board = [["red", bad], ["blue", "red"]]
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    calibrate_palette(board, self.valid_rgb, self.valid_shooters)

    def test_accepts_none_as_empty_cell(self):
        board = [["red", None], [None, "blue"]]
        reports = calibrate_palette(board, self.valid_rgb, self.valid_shooters)
        self.assertEqual(len(reports), 1)
        self.assertFalse(reports[0]["game_taps_enabled"])
        self.assertFalse(reports[0]["gameplay_verified"])

if __name__ == "__main__":
    unittest.main()


