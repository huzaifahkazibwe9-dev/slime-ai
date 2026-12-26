"""Additional edge-case regressions for reachability_confidence.

Pure synthetic data only. No private fixtures. GAME_TAPS_ENABLED remains False.
"""
import copy
import unittest

from reachability_confidence import annotate_report, confidence_status, observation_confidence


def _sample_report(width=2, height=2):
    return {
        "board_dimensions": [width, height],
        "game_taps_enabled": False,
        "results": [
            {
                "position_id": "bottom_1",
                "scenarios": [
                    {
                        "lane_cells": [
                            {"row": 0, "column": 0},
                            {"row": 0, "column": 1},
                        ],
                        "planning_eligible": False,
                    }
                ],
            }
        ],
    }


class ReachabilityConfidenceAdditionalEdgeCaseTests(unittest.TestCase):
    def test_confidence_status_string_passthrough(self):
        # String cells are returned as-is (including empty string).
        self.assertEqual(confidence_status("confirmed"), "confirmed")
        self.assertEqual(confidence_status("provisional"), "provisional")
        self.assertEqual(confidence_status(""), "")
        self.assertEqual(confidence_status("requires_confirmation"), "requires_confirmation")

    def test_confidence_status_dict_key_priority(self):
        self.assertEqual(
            confidence_status({"status": "confirmed", "confidence": "provisional"}),
            "confirmed",
        )
        self.assertEqual(
            confidence_status({"confidence_status": "provisional"}),
            "provisional",
        )
        self.assertEqual(
            confidence_status({"confidence": "requires_confirmation"}),
            "requires_confirmation",
        )
        self.assertEqual(
            confidence_status({"classification": "confirmed"}),
            "confirmed",
        )

    def test_confidence_status_unknown_for_non_string_dict_values(self):
        self.assertEqual(confidence_status({"status": 1}), "unknown")
        self.assertEqual(confidence_status({"status": None}), "unknown")
        self.assertEqual(confidence_status({"status": ""}), "unknown")
        self.assertEqual(confidence_status({"status": True}), "unknown")

    def test_confidence_status_unknown_for_non_str_non_dict(self):
        for bad in (None, 1, 3.14, True, False, [], ()):
            with self.subTest(bad=repr(bad)):
                self.assertEqual(confidence_status(bad), "unknown")

    def test_annotate_report_rejects_empty_matrix(self):
        with self.assertRaises(ValueError):
            annotate_report(_sample_report(), [])

    def test_annotate_report_rejects_zero_width_rows(self):
        with self.assertRaises(ValueError):
            annotate_report({"board_dimensions": [0, 1], "results": []}, [[]])

    def test_annotate_report_rejects_ragged_matrix(self):
        with self.assertRaises(ValueError):
            annotate_report(
                {"board_dimensions": [2, 2], "results": []},
                [["confirmed", "confirmed"], ["confirmed"]],
            )

    def test_annotate_report_rejects_non_list_rows(self):
        with self.assertRaises(ValueError):
            annotate_report(
                {"board_dimensions": [2, 2], "results": []},
                ["ab", "cd"],
            )

    def test_annotate_report_rejects_dimension_mismatch(self):
        with self.assertRaises(ValueError):
            annotate_report(
                {"board_dimensions": [3, 2], "results": []},
                [["confirmed", "confirmed"], ["confirmed", "confirmed"]],
            )

    def test_annotate_report_out_of_bounds_lane_cell_is_unknown(self):
        report = _sample_report()
        report["results"][0]["scenarios"][0]["lane_cells"] = [
            {"row": 99, "column": 0},
            {"row": 0, "column": -1},
            {"row": "0", "column": 0},
            {"row": 0, "column": True},
        ]
        matrix = [["confirmed", "confirmed"], ["confirmed", "confirmed"]]
        annotated = annotate_report(report, matrix)
        cells = annotated["results"][0]["scenarios"][0]["lane_cells"]
        self.assertEqual(
            [c["confidence_status"] for c in cells],
            ["unknown", "unknown", "unknown", "unknown"],
        )
        self.assertFalse(annotated["results"][0]["scenarios"][0]["confidence_eligible"])
        self.assertFalse(annotated["results"][0]["scenarios"][0]["planning_eligible"])
        self.assertFalse(annotated.get("game_taps_enabled", False))

    def test_annotate_report_does_not_mutate_confidence_matrix(self):
        report = _sample_report()
        matrix = [["confirmed", "provisional"], ["confirmed", "confirmed"]]
        original = copy.deepcopy(matrix)
        annotate_report(report, matrix)
        self.assertEqual(matrix, original)

    def test_annotate_report_safety_flags_remain_false(self):
        report = _sample_report()
        report["game_taps_enabled"] = True  # attempt to smuggle; should not authorize
        matrix = [["confirmed", "confirmed"], ["confirmed", "confirmed"]]
        annotated = annotate_report(report, matrix)
        # Annotator must not claim gameplay verification.
        self.assertFalse(annotated.get("gameplay_verified", False))
        # Scenario eligibility for planning must not be upgraded solely by confidence.
        scenario = annotated["results"][0]["scenarios"][0]
        self.assertTrue(scenario.get("confidence_eligible"))
        self.assertFalse(scenario.get("planning_eligible"))

    def test_observation_confidence_rejects_bool_cell(self):
        board = [["white", True], ["white", "white"]]
        with self.assertRaises(TypeError):
            observation_confidence(board)

    def test_observation_confidence_rejects_nested_list_cell(self):
        board = [["white", ["nested"]], ["white", "white"]]
        with self.assertRaises(TypeError):
            observation_confidence(board)


if __name__ == "__main__":
    unittest.main(verbosity=2)
