#!/usr/bin/env python3
"""Additional edge-case regressions for board_transition_auditor.audit_transition.

Pure offline synthetic tests. No private fixtures, no gameplay taps, no claims of verification.
"""

import copy
import unittest

from board_transition_auditor import audit_transition
import main


class AdditionalBoardTransitionEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.before = [["red", "blue"], ["cyan", None]]
        self.after = [["red", None], ["cyan", None]]
        self.before_orig = copy.deepcopy(self.before)
        self.after_orig = copy.deepcopy(self.after)

    def test_valid_removal_advisory(self):
        result = audit_transition(self.before, self.after)
        self.assertTrue(result["valid"])
        self.assertEqual(result["removed"], 1)
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))
        # Inputs not mutated
        self.assertEqual(self.before, self.before_orig)
        self.assertEqual(self.after, self.after_orig)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_non_list_boards(self):
        with self.assertRaises(TypeError):
            audit_transition(None, self.after)
        with self.assertRaises(TypeError):
            audit_transition(self.before, "not-a-board")
        with self.assertRaises(TypeError):
            audit_transition({}, {})

    def test_rejects_non_list_rows(self):
        with self.assertRaises(TypeError):
            audit_transition([["red", "blue"], "not-a-row"], self.after)
        with self.assertRaises(TypeError):
            audit_transition(self.before, [["red"], None])

    def test_rejects_empty_boards(self):
        with self.assertRaises(ValueError):
            audit_transition([], [])
        with self.assertRaises(ValueError):
            audit_transition([[]], [[]])

    def test_rejects_non_string_non_none_cells(self):
        with self.assertRaises(TypeError):
            audit_transition([[1, "blue"]], [[None, "blue"]])
        with self.assertRaises(TypeError):
            audit_transition([["red", True]], [["red", None]])
        with self.assertRaises(TypeError):
            audit_transition([["red", 3.14]], [["red", None]])

    def test_rejects_empty_or_whitespace_strings(self):
        with self.assertRaises(ValueError):
            audit_transition([[""]], [[None]])
        with self.assertRaises(ValueError):
            audit_transition([["  \t "]], [["blue"]])

    def test_mismatched_dimensions_fail_closed(self):
        with self.assertRaises(ValueError):
            audit_transition([["red"]], [["red", "blue"]])
        with self.assertRaises(ValueError):
            audit_transition([["a", "b"], ["c"]], [["a", "b"], ["c", "d"]])

    def test_added_and_recoloured_remain_invalid(self):
        result = audit_transition([[None]], [["red"]])
        self.assertFalse(result["valid"])
        self.assertIn("New occupied tiles appeared", result["errors"])
        result = audit_transition([["red"]], [["blue"]])
        self.assertFalse(result["valid"])
        self.assertIn("Existing tiles changed colour", result["errors"])

    def test_no_gameplay_flags_and_taps_disabled(self):
        result = audit_transition(self.before, self.after)
        # Explicit fail-closed flags must be present and False
        for key in ("game_taps_enabled", "gameplay_verified", "live_execution_allowed", "board_transition_verified"):
            self.assertIn(key, result)
            self.assertFalse(result[key])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
