#!/usr/bin/env python3
"""Additional edge-case regressions for edge_change_guard.inspect_edge_changes.

Fail-closed TypeError/ValueError on non-list boards, non-list rows, empty
boards, non-rectangular boards, empty rows, and invalid cell values
(bool, non-string, empty/whitespace). Pure synthetic valid path leaves
inputs unmutated, reports board_transition_verified=False and
game_taps_enabled=False, and makes no verification claims.
GAME_TAPS_ENABLED remains False. Offline/advisory only.
No private fixtures. No gameplay taps.
"""

import unittest
import copy

from edge_change_guard import inspect_edge_changes
import main


class AdditionalEdgeChangeGuardEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid = [["white", "white", "white"],
                      ["white", None, "white"],
                      ["white", "white", "white"]]

    def test_rejects_non_list_boards(self):
        for bad in (None, "board", 1, True, {}, ()):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    inspect_edge_changes(bad, self.valid)
                with self.assertRaises(TypeError):
                    inspect_edge_changes(self.valid, bad)

    def test_rejects_non_list_rows(self):
        bad_prev = ["abc", ["white", "white", "white"], ["white", "white", "white"]]
        bad_curr = [["white", "white", "white"], "xyz", ["white", "white", "white"]]
        with self.assertRaises(TypeError):
            inspect_edge_changes(bad_prev, self.valid)
        with self.assertRaises(TypeError):
            inspect_edge_changes(self.valid, bad_curr)
        # String-as-row previously accepted; now rejected
        with self.assertRaises(TypeError):
            inspect_edge_changes(["ab"], ["cd"])

    def test_rejects_empty_boards_and_rows(self):
        with self.assertRaises(ValueError):
            inspect_edge_changes([], [])
        with self.assertRaises(ValueError):
            inspect_edge_changes([[]], [[]])
        with self.assertRaises(ValueError):
            inspect_edge_changes([["white"]], [[]])

    def test_rejects_non_rectangular_and_mismatched_rows(self):
        ragged = [["white", "white"], ["white"]]
        with self.assertRaises(ValueError):
            inspect_edge_changes(ragged, ragged)
        short = [["white", "white"], ["white", "white"]]
        long_ = [["white", "white", "white"], ["white", "white", "white"], ["white", "white", "white"]]
        with self.assertRaises(ValueError):
            inspect_edge_changes(short, long_)

    def test_rejects_invalid_cells(self):
        base = [["white", "white"], ["white", "white"]]
        for bad_cell in (True, False, 1, 1.5, [], {}, "   ", "", "\t"):
            board = [row[:] for row in base]
            board[0][1] = bad_cell
            with self.subTest(cell=repr(bad_cell)):
                with self.assertRaises((TypeError, ValueError)):
                    inspect_edge_changes(board, board)

    def test_valid_path_unmutated_advisory_only(self):
        prev = copy.deepcopy(self.valid)
        curr = copy.deepcopy(self.valid)
        curr[0][0] = "green"
        original_prev = copy.deepcopy(prev)
        original_curr = copy.deepcopy(curr)
        result = inspect_edge_changes(prev, curr)
        self.assertEqual(prev, original_prev)
        self.assertEqual(curr, original_curr)
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertIn(result["status"], (
            "EDGE_CHANGE_REQUIRES_VALIDATION",
            "SUSPICIOUS_EDGE_ONLY_CHANGE",
            "INTERIOR_CHANGE_REQUIRES_VALIDATION",
            "UNCHANGED",
        ))
        self.assertGreaterEqual(result["changed_cells"], 1)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_none_empty_cells_accepted(self):
        prev = [[None, "white"], ["white", None]]
        curr = [[None, "green"], ["white", None]]
        result = inspect_edge_changes(prev, curr)
        self.assertEqual(result["changed_cells"], 1)
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
