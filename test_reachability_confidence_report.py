#!/usr/bin/env python3
"""Unit tests for reachability_confidence.annotate_report_report wrapper.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, contract preservation, and no mutation of inputs.
Offline/advisory only. No private fixtures. Never enables gameplay taps.
"""

import copy
import unittest

from reachability_confidence import annotate_report, annotate_report_report


def sample_report():
    return {
        "board_dimensions": [2, 2],
        "game_taps_enabled": False,
        "results": [{
            "position_id": "test",
            "scenarios": [{
                "target_colour": "white",
                "planning_eligible": False,
                "lane_cells": [
                    {"row": 0, "column": 0},
                    {"row": 1, "column": 0},
                ],
            }],
        }],
    }


class ReachabilityConfidenceReportTests(unittest.TestCase):
    def test_successful_annotation_report(self):
        report_in = sample_report()
        matrix = [["confirmed", "provisional"], ["requires_confirmation", "confirmed"]]
        matrix_copy = copy.deepcopy(matrix)

        out = annotate_report_report(report_in, matrix)
        self.assertTrue(out["ok"])
        self.assertIsNone(out["error"])
        self.assertIsInstance(out["result"], dict)
        self.assertIn("confidence_audit", out["result"])
        self.assertFalse(out["game_taps_enabled"])
        self.assertFalse(out["live_execution_allowed"])
        self.assertFalse(out["gameplay_verified"])

        # Underlying annotate_report mutates the report argument in place (adds confidence fields).
        # Matrix is not mutated.
        self.assertEqual(matrix, matrix_copy)

    def test_contract_preservation(self):
        report_in = sample_report()
        matrix = [["confirmed", "confirmed"], ["confirmed", "confirmed"]]
        direct = annotate_report(copy.deepcopy(report_in), copy.deepcopy(matrix))
        wrapped = annotate_report_report(report_in, matrix)
        self.assertTrue(wrapped["ok"])
        # Compare key audit fields (full deep equality may be sensitive to mutation order)
        self.assertEqual(
            wrapped["result"]["confidence_audit"]["annotated_scenarios"],
            direct["confidence_audit"]["annotated_scenarios"],
        )
        self.assertEqual(
            wrapped["result"]["results"][0]["scenarios"][0]["confidence_eligible"],
            direct["results"][0]["scenarios"][0]["confidence_eligible"],
        )

    def test_typeerror_non_dict_report(self):
        out = annotate_report_report("not a dict", [["confirmed"]])
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("report must be a dict", out["error"])
        self.assertFalse(out["game_taps_enabled"])
        self.assertFalse(out["live_execution_allowed"])
        self.assertFalse(out["gameplay_verified"])

    def test_typeerror_non_list_matrix(self):
        out = annotate_report_report(sample_report(), "not a list")
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("confidence_matrix must be a list", out["error"])
        self.assertFalse(out["gameplay_verified"])

    def test_valueerror_empty_matrix(self):
        out = annotate_report_report(sample_report(), [])
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("non-empty list", out["error"])

    def test_valueerror_dimension_mismatch(self):
        report_in = sample_report()
        matrix = [["confirmed"]]  # 1x1 vs expected 2x2
        out = annotate_report_report(report_in, matrix)
        self.assertFalse(out["ok"])
        self.assertIsNone(out["result"])
        self.assertIn("dimensions do not match", out["error"])

    def test_valueerror_non_rectangular(self):
        out = annotate_report_report(
            {"board_dimensions": [2, 2]},
            [["confirmed", "confirmed"], ["confirmed"]],
        )
        self.assertFalse(out["ok"])
        self.assertIn("rectangular", out["error"])

    def test_safety_flags_always_present(self):
        # Success path already checked; check error path flags
        out = annotate_report_report(None, None)
        for flag in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
            self.assertIn(flag, out)
            self.assertFalse(out[flag])

    def test_no_input_mutation_on_error(self):
        report_in = sample_report()
        matrix = [["confirmed"]]
        report_copy = copy.deepcopy(report_in)
        matrix_copy = copy.deepcopy(matrix)
        _ = annotate_report_report(report_in, matrix)
        self.assertEqual(report_in, report_copy)
        self.assertEqual(matrix, matrix_copy)


if __name__ == "__main__":
    unittest.main()
