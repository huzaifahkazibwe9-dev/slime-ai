#!/usr/bin/env python3
"""Unit tests for color_matcher.build_color_match_candidates_report.

Confirms structural advisory results only, safety flags always False,
fail-closed on malformed inputs, underlying contracts preserved.
Pure offline. No private fixtures. Never enables taps.
"""

import unittest

from color_matcher import (
    build_color_match_candidates_report,
    build_color_match_report,
    THRESHOLD,
)


def _minimal_board(rows=2, cols=2, fill=(10, 20, 30)):
    """Synthetic rectangular RGB grid (in-memory only)."""
    return {
        "raw_rgb": [[list(fill) for _ in range(cols)] for _ in range(rows)]
    }


def _minimal_shooter(sid="s1", name="red", rgb=(10, 20, 30), ammo=5):
    return {
        "id": sid,
        "color": {"name": name, "rgb": list(rgb)},
        "ammo": ammo,
    }


class ColorMatcherReportTests(unittest.TestCase):
    def test_success_synthetic_and_flags(self):
        board = _minimal_board()
        shooters = {"visible_shooters": [_minimal_shooter()]}
        report = build_color_match_candidates_report(board, shooters, threshold=10.0)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["board_dimensions"], [2, 2])
        self.assertFalse(report["result"]["confirmed_targets"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_contract_preserved(self):
        board = _minimal_board()
        shooters = {"visible_shooters": [_minimal_shooter()]}
        direct = build_color_match_report(board, shooters, threshold=5.0)
        wrapped = build_color_match_candidates_report(board, shooters, threshold=5.0)
        self.assertTrue(wrapped["ok"])
        self.assertEqual(set(direct.keys()), set(wrapped["result"].keys()))
        self.assertEqual(direct["board_dimensions"], wrapped["result"]["board_dimensions"])
        self.assertEqual(direct["results"][0]["shooter_id"], wrapped["result"]["results"][0]["shooter_id"])
        self.assertFalse(wrapped["game_taps_enabled"])

    def test_type_error_fail_closed(self):
        for bad_board in (None, [], "x", 1, True):
            with self.subTest(bad_board=type(bad_board).__name__):
                report = build_color_match_candidates_report(bad_board, {"visible_shooters": []})
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

        board = _minimal_board()
        for bad_shooters in (None, [], "x", 1):
            with self.subTest(bad_shooters=type(bad_shooters).__name__):
                report = build_color_match_candidates_report(board, bad_shooters)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertFalse(report["game_taps_enabled"])

    def test_value_error_fail_closed(self):
        board = _minimal_board()
        shooters = {"visible_shooters": []}
        for bad_thresh in (True, -1, float("nan"), float("inf"), "10"):
            with self.subTest(bad_thresh=repr(bad_thresh)):
                report = build_color_match_candidates_report(board, shooters, threshold=bad_thresh)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertFalse(report["game_taps_enabled"])

        # Invalid RGB
        bad_board = {"raw_rgb": [[[1, 2, "x"]]]}
        report = build_color_match_candidates_report(bad_board, shooters)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["gameplay_verified"])

    def test_safety_flags_present_on_error_and_success(self):
        success = build_color_match_candidates_report(
            _minimal_board(), {"visible_shooters": [_minimal_shooter()]}
        )
        error = build_color_match_candidates_report(None, {})
        for report in (success, error):
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_no_mutation_of_inputs(self):
        board = _minimal_board()
        original_board = {
            "raw_rgb": [row[:] for row in board["raw_rgb"]]
        }
        shooters = {"visible_shooters": [_minimal_shooter()]}
        original_shooters = {
            "visible_shooters": [dict(s) for s in shooters["visible_shooters"]]
        }
        build_color_match_candidates_report(board, shooters)
        self.assertEqual(board["raw_rgb"], original_board["raw_rgb"])
        self.assertEqual(shooters["visible_shooters"][0]["id"], original_shooters["visible_shooters"][0]["id"])

    def test_default_threshold_used(self):
        board = _minimal_board()
        shooters = {"visible_shooters": [_minimal_shooter()]}
        report = build_color_match_candidates_report(board, shooters)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["threshold"], float(THRESHOLD))


if __name__ == "__main__":
    unittest.main()
