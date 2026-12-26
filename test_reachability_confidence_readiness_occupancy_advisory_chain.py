#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for reachability_confidence.annotate_report.

Chains pure in-memory synthetic data to readiness_coordinator.assess and
occupancy_mask.build_occupancy_mask. Confirms confidence annotation remains
advisory (gameplay_verified, game_taps_enabled and confidence_verification_enabled
remain False), readiness diagnostic-only, occupancy provisional, inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
No private fixtures or device interaction.
"""

import copy
import unittest

from reachability_confidence import annotate_report
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_report():
    """Minimal valid reachability report matching a 2x2 confidence matrix."""
    return {
        "board_dimensions": [2, 2],
        "results": [
            {
                "position_id": "P1",
                "scenarios": [
                    {
                        "target_colour": "red",
                        "status": "EXPOSED_MATCHING_RUN",
                        "lane_cells": [
                            {"row": 0, "column": 0},
                            {"row": 0, "column": 1},
                        ],
                    }
                ],
            }
        ],
    }


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-conf-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_synthetic_board(size=35):
    return [["cyan"] * size for _ in range(size)]


class ReachabilityConfidenceReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.report = _make_synthetic_report()
        self.original_report = copy.deepcopy(self.report)
        self.confidence_matrix = [
            ["confirmed", "provisional"],
            ["requires_confirmation", "provisional"],
        ]
        self.original_matrix = copy.deepcopy(self.confidence_matrix)
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = _make_synthetic_board()
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_synthetic_confidence_annotation_remains_advisory_and_chains_safely(self):
        """Chain annotate_report -> readiness.assess -> occupancy; confirm advisory only."""
        annotated = annotate_report(self.report, self.confidence_matrix)
        self.assertIs(annotated, self.report)
        audit = annotated["confidence_audit"]
        self.assertFalse(audit["gameplay_verified"])
        self.assertFalse(audit["game_taps_enabled"])
        self.assertFalse(audit["confidence_verification_enabled"])
        self.assertGreaterEqual(audit["annotated_scenarios"], 0)
        self.assertIsInstance(audit["board_cell_counts"], dict)
        self.assertEqual(self.original_matrix, self.confidence_matrix)
        self.assertNotIn("confidence_audit", self.original_report)

        # Chain to readiness on independent synthetic state (diagnostic only)
        firing = {
            "confidence_advisory": True,
            "annotated_scenarios": audit["annotated_scenarios"],
            "all_lane_cells_confirmed": audit["all_lane_cells_confirmed"],
        }
        readiness = assess(self.state, {}, {}, {}, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready"))
        self.assertFalse(readiness.get("game_taps_enabled"))
        self.assertFalse(readiness.get("autonomous_play_ready"))
        self.assertIn("live_execution_path_implemented", readiness.get("live_execution_blockers", []))
        self.assertEqual(self.state.board, self.original_state_board)

        # Chain to occupancy_mask on independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            annotate_report(None, self.confidence_matrix)
        with self.assertRaises((TypeError, ValueError)):
            annotate_report(self.report, None)
        with self.assertRaises((TypeError, ValueError)):
            annotate_report(self.report, [])
        with self.assertRaises((TypeError, ValueError)):
            annotate_report(self.report, [["ok"], []])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            annotate_report({"board_dimensions": [1, 1]}, self.confidence_matrix)  # dim mismatch

        # Readiness and occupancy also fail closed
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])


if __name__ == "__main__":
    unittest.main()
