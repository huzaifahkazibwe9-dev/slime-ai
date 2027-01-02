"""Synthetic offline unit tests for sequential_firing_simulator validate_*_report wrappers.

Offline/advisory only. No private fixtures. Safety flags remain explicitly False.
"""

import unittest
from copy import deepcopy

from sequential_firing_simulator import (
    validate_board,
    validate_shooter,
    validate_board_report,
    validate_shooter_report,
    DIRECTIONS,
)


class ValidateBoardReportTests(unittest.TestCase):
    def setUp(self):
        self.valid_board = [
            ["red", "blue", None],
            ["green", "red", "blue"],
            [None, "green", "red"],
        ]

    def test_successful_validation_returns_ok_true_and_dimensions(self):
        report = validate_board_report(self.valid_board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"], (3, 3))

    def test_contract_preservation_with_underlying_function(self):
        underlying = validate_board(self.valid_board)
        report = validate_board_report(self.valid_board)
        self.assertEqual(report["result"], underlying)

    def test_safety_flags_are_explicitly_false(self):
        report = validate_board_report(self.valid_board)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_non_list_is_fail_closed(self):
        report = validate_board_report("not a board")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertIn("list", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_on_empty_board_is_fail_closed(self):
        report = validate_board_report([])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)

    def test_valueerror_on_non_rectangular_is_fail_closed(self):
        bad = [["red", "blue"], ["green"]]
        report = validate_board_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("rectangular", report["error"].lower())

    def test_typeerror_on_non_string_cell_is_fail_closed(self):
        bad = [["red", 42, None]]
        report = validate_board_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"].lower())

    def test_no_mutation_of_input(self):
        board_before = deepcopy(self.valid_board)
        validate_board_report(self.valid_board)
        self.assertEqual(self.valid_board, board_before)


class ValidateShooterReportTests(unittest.TestCase):
    def setUp(self):
        self.valid_shooter = {
            "direction": "top_down",
            "lane": 0,
            "colour": "red",
            "ammo": 3,
        }

    def test_successful_validation_returns_ok_true(self):
        report = validate_shooter_report(self.valid_shooter)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsNone(report["result"])

    def test_contract_preservation_with_underlying_function(self):
        # validate_shooter returns None on success
        underlying = validate_shooter(self.valid_shooter)
        report = validate_shooter_report(self.valid_shooter)
        self.assertIsNone(underlying)
        self.assertIsNone(report["result"])
        self.assertTrue(report["ok"])

    def test_safety_flags_are_explicitly_false(self):
        report = validate_shooter_report(self.valid_shooter)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_non_dict_is_fail_closed(self):
        report = validate_shooter_report("not a shooter")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertIn("dictionary", report["error"].lower())

    def test_valueerror_on_missing_fields_is_fail_closed(self):
        bad = {"direction": "top_down", "lane": 0}
        report = validate_shooter_report(bad)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("missing", report["error"].lower())

    def test_valueerror_on_unsupported_direction_is_fail_closed(self):
        bad = dict(self.valid_shooter)
        bad["direction"] = "diagonal"
        report = validate_shooter_report(bad)
        self.assertFalse(report["ok"])
        self.assertIn("unsupported", report["error"].lower())

    def test_typeerror_on_bool_lane_is_fail_closed(self):
        bad = dict(self.valid_shooter)
        bad["lane"] = True
        report = validate_shooter_report(bad)
        self.assertFalse(report["ok"])
        self.assertIn("integer", report["error"].lower())

    def test_valueerror_on_negative_ammo_is_fail_closed(self):
        bad = dict(self.valid_shooter)
        bad["ammo"] = -1
        report = validate_shooter_report(bad)
        self.assertFalse(report["ok"])
        self.assertIn("non-negative", report["error"].lower())

    def test_all_directions_accepted(self):
        for direction in DIRECTIONS:
            shooter = dict(self.valid_shooter)
            shooter["direction"] = direction
            report = validate_shooter_report(shooter)
            self.assertTrue(report["ok"], msg=f"direction={direction}")
            self.assertIsNone(report["error"])

    def test_no_mutation_of_input(self):
        shooter_before = deepcopy(self.valid_shooter)
        validate_shooter_report(self.valid_shooter)
        self.assertEqual(self.valid_shooter, shooter_before)


if __name__ == "__main__":
    unittest.main()
