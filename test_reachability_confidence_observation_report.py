#!/usr/bin/env python3
"""Unit tests for reachability_confidence.observation_confidence_report wrapper.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, contract preservation, and no mutation of inputs.
Offline/advisory only. No private fixtures. Never enables gameplay taps.
"""

import copy
import unittest

from reachability_confidence import observation_confidence, observation_confidence_report


class ReachabilityConfidenceObservationReportTests(unittest.TestCase):
    def test_successful_observation_report(self):
        board = [["red", "red", "blue"], ["red", "cyan", "blue"], ["blue", "blue", "blue"]]
        board_copy = copy.deepcopy(board)

        out = observation_confidence_report(board)
        self.assertTrue(out["ok"])
        self.assertIsNone(out["error"])
        self.assertIsInstance(out["result"], list)
        self.assertEqual(len(out["result"]), 3)
        self.assertEqual(len(out["result"][0]), 3)
        # Boundary cells require confirmation; interior provisional
        self.assertEqual(out["result"][0][0], "requires_confirmation")
        self.assertEqual(out["result"][1][1], "provisional")
        self.assertFalse(out["game_taps_enabled"])
        self.assertFalse(out["live_execution_allowed"])
        self.assertFalse(out["gameplay_verified"])

        # Input board is not mutated
        self.assertEqual(board, board_copy)

    def test_contract_preservation(self):
        board = [["a", "b"], ["c", "d"]]
        direct = observation_confidence(copy.deepcopy(board))
        wrapped = observation_confidence_report(board)
        self.assertTrue(wrapped["ok"])
        self.assertEqual(wrapped["result"], direct)

    def test_typeerror_non_list_board(self):
        out = observation_confidence_report("not a list")
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("Board must be a list", out["error"])
        self.assertFalse(out["game_taps_enabled"])
        self.assertFalse(out["live_execution_allowed"])
        self.assertFalse(out["gameplay_verified"])

    def test_valueerror_empty_board(self):
        out = observation_confidence_report([])
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("non-empty list", out["error"])

    def test_typeerror_non_list_row(self):
        out = observation_confidence_report([["red"], "not a list"])
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("Board rows must be lists", out["error"])

    def test_valueerror_non_rectangular(self):
        out = observation_confidence_report([["red", "blue"], ["red"]])
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("rectangular", out["error"])

    def test_valueerror_empty_row(self):
        out = observation_confidence_report([[]])
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("rectangular", out["error"])

    def test_typeerror_non_string_colour(self):
        out = observation_confidence_report([[1, "red"]])
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("Invalid colour label", out["error"])

    def test_valueerror_empty_colour(self):
        out = observation_confidence_report([["red", "   "]])
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("Invalid colour label", out["error"])

    def test_safety_flags_always_present(self):
        out = observation_confidence_report(None)
        for flag in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
            self.assertIn(flag, out)
            self.assertFalse(out[flag])

    def test_no_input_mutation_on_error(self):
        board = [["red"]]
        board_copy = copy.deepcopy(board)
        _ = observation_confidence_report(board)
        # On error path the function raises before mutation; board remains unchanged
        self.assertEqual(board, board_copy)


if __name__ == "__main__":
    unittest.main()
