#!/usr/bin/env python3
"""Additional edge-case regressions for reachability_auditor.trace_lane and audit.

Pure offline synthetic tests. No private fixtures, no gameplay taps, no claims of verification.
"""

import copy
import unittest

from reachability_auditor import trace_lane, audit
import main


class AdditionalReachabilityAuditorEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "blue", "cyan"],
            ["green", "yellow", "red"],
            ["blue", "cyan", "green"],
        ]
        self.board_orig = copy.deepcopy(self.board)
        self.first_cell = (0, 0)
        self.direction = "right"
        self.target = "red"

    def test_valid_synthetic_trace_advisory(self):
        result = trace_lane(self.board, self.first_cell, self.direction, self.target)
        self.assertIn("status", result)
        self.assertEqual(result["target_colour"], self.target)
        self.assertIsInstance(result["lane_cells"], list)
        self.assertGreaterEqual(result["lane_length"], 1)
        # No gameplay verification flags
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("game_taps_enabled", False))
        # Inputs not mutated
        self.assertEqual(self.board, self.board_orig)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_non_list_board(self):
        with self.assertRaises(TypeError):
            trace_lane(None, self.first_cell, self.direction, self.target)
        with self.assertRaises(TypeError):
            trace_lane("board", self.first_cell, self.direction, self.target)
        with self.assertRaises(TypeError):
            trace_lane({}, self.first_cell, self.direction, self.target)

    def test_rejects_empty_or_ragged_board(self):
        with self.assertRaises(ValueError):
            trace_lane([], self.first_cell, self.direction, self.target)
        with self.assertRaises(ValueError):
            trace_lane([["a"], ["b", "c"]], self.first_cell, self.direction, self.target)

    def test_rejects_non_list_rows(self):
        with self.assertRaises(TypeError):
            trace_lane([["red"], "not-row"], self.first_cell, self.direction, self.target)

    def test_rejects_invalid_cells(self):
        with self.assertRaises(TypeError):
            trace_lane([[1]], (0, 0), "right", "red")
        with self.assertRaises(TypeError):
            trace_lane([[True]], (0, 0), "right", "red")
        with self.assertRaises(ValueError):
            trace_lane([[""]], (0, 0), "right", "red")
        with self.assertRaises(ValueError):
            trace_lane([["   "]], (0, 0), "right", "red")
        # None is allowed as empty-cell marker
        result = trace_lane([[None]], (0, 0), "right", "red")
        self.assertEqual(result["lane_length"], 1)

    def test_rejects_invalid_first_cell(self):
        with self.assertRaises(TypeError):
            trace_lane(self.board, None, self.direction, self.target)
        with self.assertRaises(TypeError):
            trace_lane(self.board, [0], self.direction, self.target)
        with self.assertRaises(TypeError):
            trace_lane(self.board, (0, True), self.direction, self.target)
        with self.assertRaises(TypeError):
            trace_lane(self.board, (0.5, 0), self.direction, self.target)
        with self.assertRaises(ValueError):
            trace_lane(self.board, (10, 0), self.direction, self.target)
        with self.assertRaises(ValueError):
            trace_lane(self.board, (-1, 0), self.direction, self.target)

    def test_rejects_invalid_direction(self):
        with self.assertRaises(TypeError):
            trace_lane(self.board, self.first_cell, None, self.target)
        with self.assertRaises(TypeError):
            trace_lane(self.board, self.first_cell, 1, self.target)
        with self.assertRaises(ValueError):
            trace_lane(self.board, self.first_cell, "diagonal", self.target)
        with self.assertRaises(ValueError):
            trace_lane(self.board, self.first_cell, "", self.target)

    def test_rejects_invalid_target_colour(self):
        with self.assertRaises(TypeError):
            trace_lane(self.board, self.first_cell, self.direction, None)
        with self.assertRaises(TypeError):
            trace_lane(self.board, self.first_cell, self.direction, 1)
        with self.assertRaises(ValueError):
            trace_lane(self.board, self.first_cell, self.direction, "")
        with self.assertRaises(ValueError):
            trace_lane(self.board, self.first_cell, self.direction, "   ")

    def test_audit_rejects_non_dicts(self):
        board_data = {"board": self.board}
        calibration = {}
        observations = {}
        with self.assertRaises(TypeError):
            audit(None, calibration, observations)
        with self.assertRaises(TypeError):
            audit(board_data, None, observations)
        with self.assertRaises(TypeError):
            audit(board_data, calibration, None)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_no_gameplay_flags_and_taps_disabled(self):
        result = trace_lane([["red"]], (0, 0), "right", "red")
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertEqual(self.board, self.board_orig)

    def test_audit_explicit_live_execution_flag(self):
        board_data = {"board": self.board, "snapshot_id": "test", "timestamp_identified": False}
        calibration = {"verified_by_user": True, "image_size": [100, 100], "shooters": []}
        observations = {"observations": [], "timestamp_identified": False, "identity_verified": False, "gameplay_verified": False}
        report = audit(board_data, calibration, observations)
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
