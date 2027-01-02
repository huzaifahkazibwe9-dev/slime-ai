"""Unit tests for region_lane_mapper map_cell_report and
build_observation_confidence_report.

Fail-closed TypeError/ValueError on malformed inputs surface as ok=False.
Valid synthetic inputs return ok=True with result, no input mutation, and
explicit safety flags (game_taps_enabled=False, etc.).
GAME_TAPS_ENABLED remains False. Offline/advisory only.
"""

import copy
import unittest

from region_lane_mapper import (
    map_cell,
    map_cell_report,
    build_observation_confidence,
    build_observation_confidence_report,
)


class MapCellReportTests(unittest.TestCase):
    def setUp(self):
        self.region_grid = [["r0", "r1"], ["r2", "r3"]]
        self.cell = {"row": 0, "column": 1, "colour": "blue"}
        self.confidence = [["provisional", "requires_confirmation"],
                           ["provisional", "provisional"]]

    def test_valid_synthetic_success(self):
        report = map_cell_report(self.cell, self.region_grid)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["row"], 0)
        self.assertEqual(report["result"]["column"], 1)
        self.assertEqual(report["result"]["region_id"], "r1")
        self.assertEqual(report["result"]["colour"], "blue")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_with_confidence_grid(self):
        report = map_cell_report(self.cell, self.region_grid, self.confidence)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["board_confidence"], "requires_confirmation")

    def test_underlying_function_preserved(self):
        direct = map_cell(self.cell, self.region_grid, self.confidence)
        report = map_cell_report(self.cell, self.region_grid, self.confidence)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_valueerror_on_invalid_coordinates(self):
        report = map_cell_report({"row": "0", "column": 1}, self.region_grid)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Invalid lane-cell coordinates", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_on_out_of_bounds(self):
        report = map_cell_report({"row": 5, "column": 0, "colour": "red"}, self.region_grid)
        self.assertFalse(report["ok"])
        self.assertIn("outside board", report["error"])

    def test_typeerror_on_non_mapping_cell(self):
        report = map_cell_report(None, self.region_grid)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_flags_present_on_error(self):
        report = map_cell_report({"row": -1, "column": 0}, self.region_grid)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        cell_before = copy.deepcopy(self.cell)
        grid_before = copy.deepcopy(self.region_grid)
        conf_before = copy.deepcopy(self.confidence)
        map_cell_report(self.cell, self.region_grid, self.confidence)
        self.assertEqual(self.cell, cell_before)
        self.assertEqual(self.region_grid, grid_before)
        self.assertEqual(self.confidence, conf_before)


class BuildObservationConfidenceReportTests(unittest.TestCase):
    def test_valid_synthetic_success(self):
        board = [["red", "blue"], ["green", "yellow"]]
        report = build_observation_confidence_report(board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], list)
        self.assertEqual(len(report["result"]), 2)
        self.assertEqual(len(report["result"][0]), 2)
        for row in report["result"]:
            for cell in row:
                self.assertEqual(cell, "requires_confirmation")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_interior_provisional_on_larger_board(self):
        board = [
            ["a", "b", "c"],
            ["d", "e", "f"],
            ["g", "h", "i"],
        ]
        report = build_observation_confidence_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"][1][1], "provisional")
        self.assertEqual(report["result"][0][1], "requires_confirmation")
        self.assertEqual(report["result"][1][0], "requires_confirmation")

    def test_underlying_function_preserved(self):
        board = [["red", "blue"], ["green", "yellow"]]
        direct = build_observation_confidence(board)
        report = build_observation_confidence_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_typeerror_on_non_list_board(self):
        for bad in (None, {}, "board", 1, True):
            with self.subTest(bad=bad):
                report = build_observation_confidence_report(bad)
                self.assertFalse(report["ok"])
                self.assertIsNone(report["result"])
                self.assertIn("must be a list", report["error"])
                self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_on_empty_board(self):
        report = build_observation_confidence_report([])
        self.assertFalse(report["ok"])
        self.assertIn("non-empty", report["error"])

    def test_typeerror_on_non_list_row(self):
        report = build_observation_confidence_report(["not-a-row"])
        self.assertFalse(report["ok"])
        self.assertIn("must be a list", report["error"])

    def test_valueerror_on_ragged_board(self):
        report = build_observation_confidence_report([["a", "b"], ["c"]])
        self.assertFalse(report["ok"])
        self.assertIn("rectangular", report["error"])

    def test_typeerror_on_non_string_colour(self):
        report = build_observation_confidence_report([[1, "blue"], ["green", "yellow"]])
        self.assertFalse(report["ok"])
        self.assertIn("Expected a string", report["error"])

    def test_valueerror_on_empty_colour(self):
        report = build_observation_confidence_report([["  ", "blue"], ["green", "yellow"]])
        self.assertFalse(report["ok"])
        self.assertIn("non-empty string", report["error"])

    def test_flags_present_on_error(self):
        report = build_observation_confidence_report(None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        board = [["red", "blue"], ["green", "yellow"]]
        before = copy.deepcopy(board)
        build_observation_confidence_report(board)
        self.assertEqual(board, before)


if __name__ == "__main__":
    unittest.main()
