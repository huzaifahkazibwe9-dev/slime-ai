#!/usr/bin/env python3
"""Additional edge-case regressions for observation_pipeline.evaluate_observations.

Fail-closed TypeError on non-dict observations.
Malformed boards are rejected (REJECTED_INCOMPATIBLE_OBSERVATIONS for non-list/empty,
REJECTED_INVALID_BOARD for structural/cell type issues) without raising to caller.
Pure synthetic valid path leaves inputs unmutated with transition_verified=False,
tile_removals_verified=False, game_taps_enabled=False.
GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import copy
import unittest

from observation_pipeline import evaluate_observations
import main


def _obs(board, **extra):
    base = {
        "board": board,
        "image_size": [1080, 2220],
        "grid_size": [5, 5],
        "bounds": [201, 431, 881, 1113],
    }
    base.update(extra)
    return base


class ObservationPipelineAdditionalEdgeCases(unittest.TestCase):
    def test_non_dict_observations_raise(self):
        valid = _obs([["red"]])
        for bad in (None, [], "obs", 1, True, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    evaluate_observations(bad, valid)
                with self.assertRaises(TypeError):
                    evaluate_observations(valid, bad)

    def test_malformed_boards_rejected_not_raised(self):
        valid_board = [["red", "blue"], ["green", "yellow"]]
        valid = _obs(valid_board)
        # Non-list and empty hit the early incompatible path
        for bad_board, expected in (
            (None, "REJECTED_INCOMPATIBLE_OBSERVATIONS"),
            ([], "REJECTED_INCOMPATIBLE_OBSERVATIONS"),
        ):
            with self.subTest(bad_board=bad_board):
                bad = _obs(bad_board)
                result = evaluate_observations(valid, bad)
                self.assertEqual(result["status"], expected)
                self.assertFalse(result["transition_verified"])
                self.assertFalse(result["tile_removals_verified"])
                self.assertFalse(result["gameplay_verified"])
                self.assertFalse(result["live_execution_allowed"])
                self.assertFalse(result["game_taps_enabled"])

        # Structural and cell-type issues hit the guard and become INVALID_BOARD
        cases = [
            ([[]], "empty row"),
            ([["red"], ["blue", "green"]], "non-rectangular"),
            ([["red", True], ["green", "yellow"]], "bool cell"),
            ([["red", ""], ["green", "yellow"]], "empty string"),
            ([["red", "   "], ["green", "yellow"]], "whitespace cell"),
            ([["red", 1], ["green", "yellow"]], "int cell"),
        ]
        for bad_board, label in cases:
            with self.subTest(label=label):
                bad = _obs(bad_board)
                result = evaluate_observations(valid, bad)
                self.assertEqual(result["status"], "REJECTED_INVALID_BOARD")
                self.assertFalse(result["transition_verified"])
                self.assertFalse(result["tile_removals_verified"])
                self.assertFalse(result["gameplay_verified"])
                self.assertFalse(result["live_execution_allowed"])
                self.assertFalse(result["game_taps_enabled"])
                self.assertGreater(len(result["errors"]), 0)

    def test_valid_synthetic_path_unmutated_and_advisory(self):
        board = [["red", "blue"], ["green", "yellow"]]
        prev = _obs(board)
        curr = _obs([row[:] for row in board])
        original_prev = copy.deepcopy(prev)
        original_curr = copy.deepcopy(curr)
        result = evaluate_observations(prev, curr)
        self.assertEqual(result["status"], "NO_BOARD_CHANGE")
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        # Inputs not mutated
        self.assertEqual(prev, original_prev)
        self.assertEqual(curr, original_curr)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
