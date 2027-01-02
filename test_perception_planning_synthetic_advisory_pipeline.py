#!/usr/bin/env python3
"""Synthetic perception-to-planning offline advisory pipeline regression.

Chains pure in-memory functions from color_matcher, occupancy_mask,
region_graph, edge_confidence, and planning_gate on synthetic boards and
reports. Confirms all outputs remain provisional/advisory, inputs are not
mutated, GAME_TAPS_ENABLED stays False, planning remains evidence-gated,
and fail-closed behaviour on malformed inputs.

No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from color_matcher import build_color_match_report
from occupancy_mask import build_occupancy_mask
from region_graph import build_region_graph
from edge_confidence import analyze_board
from planning_gate import evaluate_planning
import main


def _make_synthetic_planning_report():
    """Minimal incomplete planning report (must keep planning evidence gated)."""
    return {
        "level": 1,
        "board_dimensions": [3, 3],
        "same_board_state_confirmed": False,
        "capture_freshness": {"fresh": False},
        "board_snapshot_id": "sha256:" + "b" * 64,
        "capture_session_id": "synthetic-offline-not-a-game-capture",
        "captured_at": "2026-12-15T12:00:00+00:00",
        "timestamp_identified": True,
        "conveyor_identity_verified": False,
        "gameplay_verified": False,
        "confidence_audit": {
            "game_taps_enabled": False,
            "source_snapshot_id": "sha256:" + "b" * 64,
            "snapshot_match_verified": True,
        },
        "results": [
            {
                "position_id": "left_1",
                "observed_ammo": 0,
                "identity_verified": False,
                "planning_eligible": False,
                "scenarios": [
                    {
                        "target_colour": "red",
                        "status": "EXPOSED_MATCHING_RUN",
                        "exposed_matching_count": 1,
                        "confidence_eligible": False,
                        "planning_eligible": False,
                    }
                ],
            }
        ],
    }


class PerceptionPlanningSyntheticAdvisoryPipelineTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            ["blue", None, "green"],
            [None, "yellow", "yellow"],
        ]
        self.original_board = copy.deepcopy(self.board)

        # Fully labelled board for modules that reject None cells
        self.labelled = [
            ["red", "red", "blue"],
            ["blue", "green", "green"],
            ["yellow", "yellow", "red"],
        ]
        self.original_labelled = copy.deepcopy(self.labelled)

        self.board_data = {
            "raw_rgb": [
                [[255, 0, 0], [250, 5, 5], [0, 0, 255]],
                [[0, 0, 200], [0, 255, 0], [10, 240, 10]],
                [[255, 255, 0], [250, 250, 20], [200, 0, 0]],
            ]
        }
        self.shooter_data = {
            "visible_shooters": [
                {
                    "id": "s1",
                    "color": {"name": "red", "rgb": [252, 2, 2]},
                    "ammo": 2,
                }
            ]
        }
        self.original_board_data = copy.deepcopy(self.board_data)
        self.original_shooter_data = copy.deepcopy(self.shooter_data)

        self.planning_report = _make_synthetic_planning_report()
        self.original_planning_report = copy.deepcopy(self.planning_report)

    def test_synthetic_perception_planning_advisory_pipeline(self):
        """Chain color_matcher → occupancy → region_graph → edge_confidence →
        planning_gate on pure synthetic data. All results must stay
        advisory/provisional; planning must remain evidence-gated.
        """
        # 1. Colour match report (provisional candidates only)
        match_report = build_color_match_report(self.board_data, self.shooter_data)
        self.assertIsInstance(match_report, dict)
        self.assertFalse(match_report.get("confirmed_targets", True))
        self.assertFalse(match_report.get("gameplay_colour_mapping_verified", True))
        self.assertFalse(match_report.get("game_taps_enabled", False))
        self.assertIn("results", match_report)
        self.assertEqual(len(match_report["results"]), 1)

        # 2. Occupancy mask is always provisional
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 3)
        self.assertEqual(occupancy.get("width"), 3)

        # 3. Region graph is structural only
        graph = build_region_graph(self.board)
        self.assertIsInstance(graph, dict)
        self.assertIn("regions", graph)
        self.assertGreater(graph.get("region_count", 0), 0)
        self.assertFalse(graph.get("game_taps_enabled", False))
        self.assertFalse(graph.get("gameplay_verified", False))

        # 4. Edge confidence analysis (advisory)
        edge = analyze_board(self.labelled)
        self.assertIsInstance(edge, dict)
        self.assertFalse(edge.get("game_taps_enabled", False))
        self.assertFalse(edge.get("gameplay_verified", False))
        self.assertFalse(edge.get("verified", False))

        # 5. Planning gate must reject incomplete evidence (fail closed / advisory)
        plan_result = evaluate_planning(self.planning_report)
        self.assertIsInstance(plan_result, dict)
        self.assertFalse(plan_result.get("gameplay_verified", True))
        self.assertFalse(plan_result.get("game_taps_enabled", True))
        self.assertFalse(plan_result.get("actions_performed", True))
        self.assertFalse(plan_result.get("planning_evidence_verified", True))
        self.assertEqual(plan_result.get("decision"), "NO_VERIFIED_PLANNING_CANDIDATES")

        # Inputs never mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.labelled, self.original_labelled)
        self.assertEqual(self.board_data, self.original_board_data)
        self.assertEqual(self.shooter_data, self.original_shooter_data)
        self.assertEqual(self.planning_report, self.original_planning_report)

        # Global safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_pipeline_inputs(self):
        """Each stage rejects clearly malformed inputs before claiming results."""
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report("not-a-dict", self.shooter_data)
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report(self.board_data, "not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["red"], ["blue", "green"]])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph(None)
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([])  # empty board
        with self.assertRaises((TypeError, ValueError)):
            evaluate_planning("not-a-report")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_planning(None)

        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
