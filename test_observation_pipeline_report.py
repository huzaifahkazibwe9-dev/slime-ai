#!/usr/bin/env python3
"""Unit tests for observation_pipeline.evaluate_observations_report.

Fail-closed TypeError/ValueError on malformed inputs surface as ok=False.
Valid synthetic observations return ok=True with result, no input mutation,
and explicit safety flags (game_taps_enabled=False, etc.).
GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import copy
import unittest

from observation_pipeline import evaluate_observations_report


def _obs(board, **extra):
    base = {
        "board": board,
        "image_size": [1080, 2220],
        "grid_size": [2, 2],
        "bounds": [201, 431, 881, 1113],
    }
    base.update(extra)
    return base


class EvaluateObservationsReportTests(unittest.TestCase):
    def test_valid_observations_ok_true_with_flags(self):
        board = [["red", "blue"], ["green", "yellow"]]
        prev = _obs(board)
        curr = _obs(board)
        prev_copy = copy.deepcopy(prev)
        curr_copy = copy.deepcopy(curr)

        report = evaluate_observations_report(prev, curr)

        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["status"], "NO_BOARD_CHANGE")
        self.assertFalse(report["result"]["transition_verified"])
        self.assertFalse(report["result"]["tile_removals_verified"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["live_execution_allowed"])
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # No mutation
        self.assertEqual(prev, prev_copy)
        self.assertEqual(curr, curr_copy)

    def test_non_dict_observations_ok_false(self):
        valid = _obs([["red"]])
        for bad in (None, [], "obs", 1, True, 1.5):
            with self.subTest(bad=bad):
                report = evaluate_observations_report(bad, valid)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertIn("must be observation dicts", report["error"])
                self.assertFalse(report["game_taps_enabled"])
                self.assertFalse(report["live_execution_allowed"])
                self.assertFalse(report["gameplay_verified"])

                report = evaluate_observations_report(valid, bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIsInstance(report["error"], str)
                self.assertFalse(report["game_taps_enabled"])

    def test_malformed_boards_still_ok_true_rejected_status(self):
        # Malformed boards are rejected inside evaluate_observations without raising
        valid_board = [["red", "blue"], ["green", "yellow"]]
        valid = _obs(valid_board)
        bad = _obs(None)
        report = evaluate_observations_report(valid, bad)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(
            report["result"]["status"],
            "REJECTED_INCOMPATIBLE_OBSERVATIONS",
        )
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_always_present(self):
        for prev, curr in (
            (_obs([["a"]]), _obs([["a"]])),
            (None, _obs([["a"]])),
            (_obs([["a"]]), []),
        ):
            report = evaluate_observations_report(prev, curr)
            self.assertIn("ok", report)
            self.assertIn("result", report)
            self.assertIn("error", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
