import unittest
import copy

from occupancy_mask import build_occupancy_mask, build_occupancy_mask_report


class TestOccupancyMaskReport(unittest.TestCase):
    def test_valid_mask_report(self):
        board = [["red", "cyan", None], ["green", "blue", "yellow"]]
        report = build_occupancy_mask_report(board)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["height"], 2)
        self.assertEqual(report["result"]["width"], 3)
        self.assertEqual(report["result"]["foreground_total"], 3)
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_type_error_surfaced_as_report(self):
        report = build_occupancy_mask_report(None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list", report["error"].lower())
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_value_error_surfaced_as_report(self):
        report = build_occupancy_mask_report([])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty", report["error"].lower())
        self.assertIs(report["game_taps_enabled"], False)

    def test_non_rectangular_value_error(self):
        report = build_occupancy_mask_report([["red"], ["blue", "green"]])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("rectangular", report["error"].lower())
        self.assertIs(report["game_taps_enabled"], False)

    def test_invalid_cell_type(self):
        report = build_occupancy_mask_report([[1, "red"]])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"].lower())
        self.assertIs(report["game_taps_enabled"], False)

    def test_empty_string_cell(self):
        report = build_occupancy_mask_report([[""]])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIs(report["game_taps_enabled"], False)

    def test_flags_always_present(self):
        cases = (
            [["red", "cyan"]],
            None,
            [],
            [["red"], ["blue", "green"]],
            [[1]],
        )
        for board in cases:
            report = build_occupancy_mask_report(board)
            for key in (
                "game_taps_enabled",
                "live_execution_allowed",
                "gameplay_verified",
            ):
                self.assertIn(key, report)
                self.assertIs(report[key], False)

    def test_underlying_contract_unchanged(self):
        board = [["red", None]]
        result = build_occupancy_mask(board)
        self.assertIn("mask", result)
        self.assertIs(result["game_taps_enabled"], False)
        self.assertIs(result["verified"], False)

    def test_no_mutation_of_input(self):
        board = [["red", "cyan"], [None, "blue"]]
        original = copy.deepcopy(board)
        report = build_occupancy_mask_report(board)
        self.assertTrue(report["ok"])
        self.assertEqual(board, original)
        # also on error path
        bad = [1]
        bad_orig = copy.deepcopy(bad)
        report_err = build_occupancy_mask_report(bad)
        self.assertFalse(report_err["ok"])
        self.assertEqual(bad, bad_orig)


if __name__ == "__main__":
    unittest.main()
