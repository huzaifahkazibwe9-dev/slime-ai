#!/usr/bin/env python3
"""Additional edge-case regressions for color_matcher.build_color_match_report.

Fail-closed TypeError/ValueError on non-dict board_data/shooter_data, bad threshold,
malformed raw_rgb (non-list, empty, non-list rows, non-rectangular, invalid RGB samples
including bool/non-finite/wrong length), malformed visible_shooters (non-list, non-dict,
bad color dict, invalid rgb/name/id/ammo).
Pure synthetic valid path leaves inputs unmutated with confirmed_targets=False,
gameplay_colour_mapping_verified=False, gameplay_verified=False,
live_execution_allowed=False, game_taps_enabled=False.
GAME_TAPS_ENABLED remains False. Offline/advisory only. No private fixtures. No gameplay taps.
"""

import unittest
import math

from color_matcher import build_color_match_report, rgb_distance
import main


def _minimal_valid_board():
    return {
        "raw_rgb": [
            [[10, 20, 30], [40, 50, 60]],
            [[70, 80, 90], [100, 110, 120]],
        ]
    }


def _minimal_valid_shooters():
    return {
        "visible_shooters": [
            {
                "id": "s1",
                "color": {"name": "red", "rgb": [10, 20, 30]},
                "ammo": 5,
            }
        ]
    }


class AdditionalColorMatcherEdgeCases(unittest.TestCase):
    def test_rejects_non_dict_board_or_shooter_data(self):
        board = _minimal_valid_board()
        shooters = _minimal_valid_shooters()
        for bad in (None, [], "str", 1, True, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    build_color_match_report(bad, shooters)
                with self.assertRaises(TypeError):
                    build_color_match_report(board, bad)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_bad_threshold(self):
        board = _minimal_valid_board()
        shooters = _minimal_valid_shooters()
        for bad in (True, False, -1, -0.1, float("nan"), float("inf"), "55", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    build_color_match_report(board, shooters, threshold=bad)
        # Zero is allowed
        report = build_color_match_report(board, shooters, threshold=0)
        self.assertEqual(report["threshold"], 0.0)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_malformed_raw_rgb(self):
        shooters = _minimal_valid_shooters()
        cases = [
            {},  # missing
            {"raw_rgb": None},
            {"raw_rgb": []},
            {"raw_rgb": "not a list"},
            {"raw_rgb": [[1, 2, 3]]},  # non-list rows? wait, this is list of list but samples not RGB
            {"raw_rgb": [[[1, 2]]]},  # wrong length
            {"raw_rgb": [[[1, 2, 3], [4, 5]]]},  # ragged
            {"raw_rgb": [[[1, 2, 3]], [[4, 5, 6], [7, 8, 9]]]},  # non-rectangular
            {"raw_rgb": [[[1, 2, True]]]},  # bool
            {"raw_rgb": [[[1, 2, float("nan")]]]},
            {"raw_rgb": [[[1, 2, float("inf")]]]},
            {"raw_rgb": [[[1, 2, "3"]]]},
        ]
        for board in cases:
            with self.subTest(board=board):
                with self.assertRaises((TypeError, ValueError)):
                    build_color_match_report(board, shooters)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_malformed_visible_shooters(self):
        board = _minimal_valid_board()
        bad_shooters = [
            {},  # missing visible_shooters
            {"visible_shooters": None},
            {"visible_shooters": "list"},
            {"visible_shooters": [None]},
            {"visible_shooters": ["str"]},
            {"visible_shooters": [{}]},  # missing color
            {"visible_shooters": [{"color": None}]},
            {"visible_shooters": [{"color": {"rgb": [1, 2, 3]}}]},  # missing name
            {"visible_shooters": [{"color": {"name": "red", "rgb": [1, 2]}}]},  # bad rgb
            {"visible_shooters": [{"color": {"name": "red", "rgb": [1, 2, 3]}, "ammo": -1}]},
            {"visible_shooters": [{"color": {"name": "red", "rgb": [1, 2, 3]}, "ammo": True}]},
            {"visible_shooters": [{"color": {"name": " ", "rgb": [1, 2, 3]}, "ammo": 1}]},
            {"visible_shooters": [{"id": "", "color": {"name": "red", "rgb": [1, 2, 3]}, "ammo": 1}]},
            {"visible_shooters": [{"id": "  ", "color": {"name": "red", "rgb": [1, 2, 3]}, "ammo": 1}]},
        ]
        for shooters in bad_shooters:
            with self.subTest(shooters=shooters):
                with self.assertRaises((TypeError, ValueError)):
                    build_color_match_report(board, shooters)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rgb_distance_fail_closed(self):
        with self.assertRaises(TypeError):
            rgb_distance([1, 2, 3], None)
        with self.assertRaises(ValueError):
            rgb_distance([1, 2], [3, 4, 5])
        with self.assertRaises(TypeError):
            rgb_distance([1, 2, True], [3, 4, 5])
        with self.assertRaises(ValueError):
            rgb_distance([1, 2, float("nan")], [3, 4, 5])
        self.assertAlmostEqual(rgb_distance([0, 0, 0], [3, 4, 0]), 5.0)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_valid_path_unmutated_and_no_verification_claims(self):
        board = _minimal_valid_board()
        shooters = _minimal_valid_shooters()
        # Deep copy check via identity of nested lists not mutated
        original_rgb = [row[:] for row in board["raw_rgb"]]
        original_shooters = [
            dict(s) for s in shooters["visible_shooters"]
        ]
        report = build_color_match_report(board, shooters, threshold=55.0)
        self.assertEqual(report["board_dimensions"], [2, 2])
        self.assertEqual(len(report["results"]), 1)
        self.assertFalse(report["confirmed_targets"])
        self.assertFalse(report["gameplay_colour_mapping_verified"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("warning", report)
        self.assertEqual(report["results"][0]["shooter_id"], "s1")
        self.assertEqual(report["results"][0]["color"], "red")
        # Inputs unmutated
        self.assertEqual(board["raw_rgb"], original_rgb)
        self.assertEqual(shooters["visible_shooters"][0]["id"], original_shooters[0]["id"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
