import json
import runpy
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from reachability_confidence import annotate_report, observation_confidence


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


class ReachabilityConfidenceTests(unittest.TestCase):
    def test_confidence_labels_attached_to_lane_cells(self):
        report = annotate_report(
            sample_report(),
            [["confirmed", "provisional"],
             ["requires_confirmation", "confirmed"]],
        )
        cells = report["results"][0]["scenarios"][0]["lane_cells"]
        self.assertEqual(
            [cell["confidence_status"] for cell in cells],
            ["confirmed", "requires_confirmation"],
        )

    def test_unconfirmed_lane_is_not_confidence_eligible(self):
        report = annotate_report(
            sample_report(),
            [["confirmed", "provisional"],
             ["requires_confirmation", "confirmed"]],
        )
        scenario = report["results"][0]["scenarios"][0]
        self.assertFalse(scenario["confidence_eligible"])
        self.assertFalse(scenario["planning_eligible"])

    def test_all_confirmed_lane_can_be_confidence_eligible(self):
        report = annotate_report(
            sample_report(),
            [["confirmed", "confirmed"],
             ["confirmed", "confirmed"]],
        )
        scenario = report["results"][0]["scenarios"][0]
        self.assertTrue(scenario["confidence_eligible"])
        # This layer must never upgrade previous planning eligibility.
        self.assertFalse(scenario["planning_eligible"])

    def test_unknown_cells_remain_ineligible(self):
        report = annotate_report(
            sample_report(),
            [["confirmed", "confirmed"],
             ["unknown", "confirmed"]],
        )
        scenario = report["results"][0]["scenarios"][0]
        self.assertFalse(scenario["confidence_eligible"])
        self.assertEqual(
            scenario["confidence_cell_counts"]["unknown"], 1
        )

    def test_screenshot_observation_cells_remain_provisional(self):
        board = [["white"] * 35 for _ in range(35)]
        confidence = observation_confidence(board)
        self.assertEqual(len(confidence), 35)
        self.assertEqual(len(confidence[0]), 35)
        self.assertEqual(
            sum(cell == "requires_confirmation" for row in confidence for cell in row),
            136,
        )
        self.assertEqual(
            sum(cell == "provisional" for row in confidence for cell in row),
            1089,
        )
        self.assertFalse(any(
            cell == "confirmed" for row in confidence for cell in row
        ))

    def test_screenshot_confidence_blocks_every_unverified_lane(self):
        confidence = observation_confidence([["white"] * 35 for _ in range(35)])
        report = {
            "board_dimensions": [35, 35],
            "game_taps_enabled": False,
            "results": [{
                "position_id": "top_1",
                "scenarios": [{
                    "target_colour": "white",
                    "planning_eligible": True,
                    "lane_cells": [
                        {"row": 0, "column": 15},
                        {"row": 1, "column": 15},
                        {"row": 2, "column": 15},
                    ],
                }],
            }],
        }
        annotated = annotate_report(report, confidence)
        scenario = annotated["results"][0]["scenarios"][0]
        self.assertFalse(scenario["confidence_eligible"])
        self.assertFalse(scenario["planning_eligible"])
        self.assertEqual(
            scenario["confidence_cell_counts"],
            {"provisional": 2, "requires_confirmation": 1},
        )
        self.assertFalse(annotated["confidence_audit"]["gameplay_verified"])
        self.assertFalse(annotated["confidence_audit"]["live_execution_allowed"])
        self.assertFalse(annotated["confidence_audit"]["game_taps_enabled"])

    def test_cli_uses_screenshot_board_confidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            board = [["white"] * 35 for _ in range(35)]
            rgb = [[[245, 245, 245] for _ in range(35)] for _ in range(35)]
            board_data = {
                "image_size": [1080, 2220],
                "grid_size": [35, 35],
                "bounds": [201, 431, 881, 1113],
                "board": board,
                "raw_rgb": rgb,
                "counts": {"white": 1225},
                "source_sha256": "9" * 64,
                "snapshot_id": "sha256:" + "9" * 64,
                "board_snapshot_id": "sha256:" + "9" * 64,
                "gameplay_verified": False,
                "vision_classification_verified": False,
                "game_taps_enabled": False,
            }
            reachability = {
                "board_dimensions": [35, 35],
                "board_snapshot_id": "sha256:" + "9" * 64,
                "game_taps_enabled": False,
                "results": [{
                    "position_id": "top_1",
                    "scenarios": [{
                        "target_colour": "white",
                        "planning_eligible": True,
                        "lane_cells": [
                            {"row": 0, "column": 15},
                            {"row": 1, "column": 15},
                        ],
                    }],
                }],
            }
            board_path = root / "board.json"
            input_path = root / "reachability.json"
            output_path = root / "confidence.json"
            board_path.write_text(json.dumps(board_data))
            input_path.write_text(json.dumps(reachability))
            argv = [
                "reachability_confidence.py",
                "--input", str(input_path),
                "--board", str(board_path),
                "--output", str(output_path),
            ]
            output = StringIO()
            with patch.object(sys, "argv", argv), redirect_stdout(output):
                runpy.run_module("reachability_confidence", run_name="__main__")
            result = json.loads(output_path.read_text())
            scenario = result["results"][0]["scenarios"][0]
            self.assertFalse(scenario["confidence_eligible"])
            self.assertFalse(scenario["planning_eligible"])
            self.assertFalse(result["confidence_audit"]["game_taps_enabled"])
            self.assertFalse(result["confidence_audit"]["live_execution_allowed"])
            self.assertTrue(result["confidence_audit"]["snapshot_match_verified"])
            self.assertEqual(
                result["confidence_audit"]["source_snapshot_id"],
                result["board_snapshot_id"],
            )

    def test_confidence_cli_rejects_different_board_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            board = [["white"] * 35 for _ in range(35)]
            rgb = [[[245, 245, 245] for _ in range(35)] for _ in range(35)]
            board_data = {
                "image_size": [1080, 2220],
                "grid_size": [35, 35],
                "bounds": [201, 431, 881, 1113],
                "board": board,
                "raw_rgb": rgb,
                "counts": {"white": 1225},
                "source_sha256": "a" * 64,
                "snapshot_id": "sha256:" + "a" * 64,
                "board_snapshot_id": "sha256:" + "a" * 64,
                "gameplay_verified": False,
                "vision_classification_verified": False,
                "game_taps_enabled": False,
            }
            reachability = {
                "board_dimensions": [35, 35],
                "board_snapshot_id": "sha256:" + "b" * 64,
                "results": [],
            }
            board_path = root / "board.json"
            input_path = root / "reachability.json"
            board_path.write_text(json.dumps(board_data))
            input_path.write_text(json.dumps(reachability))
            argv = [
                "reachability_confidence.py",
                "--input", str(input_path),
                "--board", str(board_path),
                "--output", str(root / "confidence.json"),
            ]
            with patch.object(sys, "argv", argv), self.assertRaisesRegex(
                ValueError, "snapshot does not match"
            ):
                runpy.run_module("reachability_confidence", run_name="__main__")

    def test_dimension_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            annotate_report(sample_report(), [["confirmed"]])

    def test_safety_flags_remain_disabled(self):
        report = annotate_report(
            sample_report(),
            [["confirmed", "confirmed"],
             ["confirmed", "confirmed"]],
        )
        self.assertFalse(report["confidence_audit"]["gameplay_verified"])
        self.assertFalse(report["confidence_audit"]["live_execution_allowed"])
        self.assertFalse(report["confidence_audit"]["game_taps_enabled"])

    def test_observation_confidence_rejects_invalid_colour_labels(self):
        # Non-string cells raise TypeError
        for bad in (True, None, 1, [], {}):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    observation_confidence([["red", bad]])
        # Empty and whitespace-only strings remain ValueError
        for empty in ("", "   "):
            with self.subTest(empty=empty):
                with self.assertRaisesRegex(ValueError, "Invalid colour label"):
                    observation_confidence([["red", empty]])

    def test_observation_confidence_accepts_internal_whitespace_labels(self):
        # Internal whitespace is preserved; only empty/whitespace-only are rejected.
        matrix = observation_confidence([["red blue", "cyan"]])
        self.assertEqual(matrix, [["requires_confirmation", "requires_confirmation"]])

    def test_observation_confidence_marks_boundary_vs_interior(self):
        matrix = observation_confidence([
            ["a", "b", "c"],
            ["d", "e", "f"],
            ["g", "h", "i"],
        ])
        self.assertEqual(matrix[0], ["requires_confirmation"] * 3)
        self.assertEqual(matrix[1], ["requires_confirmation", "provisional", "requires_confirmation"])
        self.assertEqual(matrix[2], ["requires_confirmation"] * 3)

    def test_annotate_report_rejects_non_dict_report(self):
        for bad in (None, [], "report", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    annotate_report(bad, [["confirmed"]])

    def test_annotate_report_rejects_non_list_matrix(self):
        for bad in (None, {}, "matrix", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    annotate_report(sample_report(), bad)

    def test_observation_confidence_rejects_non_list_board(self):
        for bad in (None, {}, "board", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    observation_confidence(bad)

    def test_observation_confidence_rejects_empty_board(self):
        with self.assertRaises(ValueError):
            observation_confidence([])


    def test_observation_confidence_rejects_non_list_rows(self):
        """Non-list rows raise TypeError (fail-closed)."""
        for bad in (None, "row", 1, True, {}):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    observation_confidence([bad])
                with self.assertRaises(TypeError):
                    observation_confidence([["red"], bad])

    def test_observation_confidence_rejects_non_string_cells(self):
        """Non-string cells raise TypeError; empty/whitespace remain ValueError."""
        for bad in (None, 1, True, [], {}, b"red"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    observation_confidence([[bad]])
        # Empty and whitespace-only strings remain ValueError
        for empty in ("", "   ", "\t"):
            with self.subTest(empty=empty):
                with self.assertRaises(ValueError):
                    observation_confidence([[empty]])

if __name__ == "__main__":
    unittest.main(verbosity=2)
