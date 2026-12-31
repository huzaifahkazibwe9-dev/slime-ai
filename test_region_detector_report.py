#!/usr/bin/env python3
"""Unit tests for region_detector.find_connected_regions_report.

Confirms structural advisory results only, safety flags always False,
fail-closed on malformed inputs, no mutation of source board, and
GAME_TAPS_ENABLED remains False. Pure offline. No private fixtures.
"""

import copy
import unittest

from region_detector import find_connected_regions_report
import main


class RegionDetectorReportTests(unittest.TestCase):
    def setUp(self):
        self.valid_board = [
            ["red", "red", "cyan"],
            ["cyan", "blue", "blue"],
            ["green", None, "red"],
        ]
        self.original = copy.deepcopy(self.valid_board)

    def test_success_path_returns_structural_result_and_safety_flags(self):
        report = find_connected_regions_report(self.valid_board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], list)
        self.assertGreater(len(report["result"]), 0)
        for region in report["result"]:
            self.assertIn("colour", region)
            self.assertIn("size", region)
            self.assertFalse(region.get("game_taps_enabled", True))
            self.assertFalse(region.get("live_execution_allowed", True))
            self.assertFalse(region.get("gameplay_verified", True))
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Source unchanged
        self.assertEqual(self.valid_board, self.original)

    def test_custom_background_still_succeeds(self):
        report = find_connected_regions_report(self.valid_board, background="red")
        self.assertTrue(report["ok"])
        self.assertIsInstance(report["result"], list)
        self.assertFalse(report["game_taps_enabled"])

    def test_fail_closed_on_non_list_board(self):
        for bad in (None, "board", 42, {}, (["red"],)):
            with self.subTest(bad=type(bad).__name__):
                report = find_connected_regions_report(bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertIn("board must be", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_empty_board(self):
        report = find_connected_regions_report([])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_fail_closed_on_non_rectangular(self):
        ragged = [["red", "blue"], ["red"]]
        report = find_connected_regions_report(ragged)
        self.assertFalse(report["ok"])
        self.assertIn("rectangular", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_fail_closed_on_non_string_background(self):
        for bad in (None, 1, True, [], {}):
            with self.subTest(bad=type(bad).__name__):
                report = find_connected_regions_report(self.valid_board, background=bad)
                self.assertFalse(report["ok"])
                self.assertIn("background must be a string", report["error"])
                self.assertFalse(report["game_taps_enabled"])

    def test_fail_closed_on_bad_cells(self):
        bad_board = [["red", True], ["cyan", "blue"]]
        report = find_connected_regions_report(bad_board)
        self.assertFalse(report["ok"])
        self.assertIn("strings or None", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_does_not_mutate_input(self):
        board = copy.deepcopy(self.valid_board)
        _ = find_connected_regions_report(board)
        self.assertEqual(board, self.original)

    def test_game_taps_remain_disabled(self):
        from command_dispatcher import TAP_ENABLED
        self.assertFalse(TAP_ENABLED)
        _ = find_connected_regions_report(self.valid_board)
        self.assertFalse(TAP_ENABLED)
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", False))


if __name__ == "__main__":
    unittest.main()
