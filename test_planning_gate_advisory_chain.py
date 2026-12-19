#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for planning_gate.evaluate_planning.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from planning_gate import evaluate_planning
from occupancy_mask import build_occupancy_mask


def _make_synthetic_report():
    """Minimal valid planning report (incomplete evidence)."""
    return {
        "level": 39,
        "board_dimensions": [2, 2],
        "same_board_state_confirmed": False,
        "capture_freshness": {"fresh": False},
        "board_snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "synthetic-offline-not-a-game-capture",
        "captured_at": "2026-11-23T10:00:00+00:00",
        "timestamp_identified": True,
        "conveyor_identity_verified": False,
        "gameplay_verified": False,
        "confidence_audit": {
            "game_taps_enabled": False,
            "source_snapshot_id": "sha256:" + "a" * 64,
            "snapshot_match_verified": True,
        },
        "results": [{
            "position_id": "left_2",
            "observed_ammo": 0,
            "identity_verified": False,
            "planning_eligible": False,
            "scenarios": [{
                "target_colour": "cyan",
                "status": "EXPOSED_MATCHING_RUN",
                "exposed_matching_count": 2,
                "confidence_eligible": False,
                "planning_eligible": False,
            }],
        }],
    }


class PlanningGateAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.report = _make_synthetic_report()
        self.original_report = copy.deepcopy(self.report)
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_planning_gate_advisory_chain(self):
        """Extend synthetic offline pipeline with planning_gate.evaluate_planning
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (gameplay_verified, game_taps_enabled and
        actions_performed remain False; planning_evidence_verified False on
        incomplete evidence), inputs not mutated, occupancy provisional,
        and fail-closed TypeError on invalid data. No private fixtures. Offline/advisory only.
        """
        # Valid synthetic report produces advisory (no eligible candidates)
        result = evaluate_planning(self.report)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertFalse(result["planning_evidence_verified"])
        self.assertEqual(result["decision"], "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertIsInstance(result["counts"], dict)
        self.assertGreaterEqual(result["counts"]["scenarios_checked"], 1)

        # Input report not mutated
        self.assertEqual(self.report, self.original_report)

        # Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)
        self.assertGreaterEqual(occupancy["foreground_total"], 0)

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            evaluate_planning(None)
        with self.assertRaises(TypeError):
            evaluate_planning([])
        with self.assertRaises(TypeError):
            evaluate_planning(self.report, candidate_report="not-a-dict")
        with self.assertRaises(TypeError):
            evaluate_planning(self.report, conveyor_calibration=42)


if __name__ == "__main__":
    unittest.main()
