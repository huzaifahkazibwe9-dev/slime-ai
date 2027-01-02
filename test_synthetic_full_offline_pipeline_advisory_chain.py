#!/usr/bin/env python3
"""Synthetic offline full-pipeline advisory-chain regression.

Chains region_detector, occupancy_mask, planning_gate and annotation_validator
on pure in-memory synthetic data. Confirms the entire path remains advisory,
evidence-gated, with no gameplay unlocks. Fail-closed on malformed inputs.
No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from region_detector import find_connected_regions
from occupancy_mask import build_occupancy_mask
from planning_gate import evaluate_planning
from annotation_validator import validate_annotation
import main


def _make_synthetic_annotation():
    """Minimal valid synthetic annotation (human_confirmed=True but purely synthetic)."""
    return {
        "annotation_version": "1.0",
        "capture_session_id": "synthetic-offline-not-a-game-capture",
        "board_snapshot_id": "sha256:" + "c" * 64,
        "annotated_at": "2026-12-17T04:00:00+00:00",
        "annotator": "synthetic-offline-reviewer",
        "human_confirmed": True,
        "notes": "Purely synthetic offline fixture; not real human evidence.",
        "shooters": [
            {
                "id": "s1",
                "color": "red",
                "ammo": 5,
                "slot": 1,
            }
        ],
    }


class SyntheticFullOfflinePipelineAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            [None, "blue", "blue"],
            ["cyan", "cyan", "cyan"],
        ]
        self.original_board = copy.deepcopy(self.board)
        self.synthetic_annotation = _make_synthetic_annotation()

    def test_synthetic_full_offline_pipeline_advisory_chain(self):
        """Full synthetic offline advisory chain: regions -> occupancy -> planning gate
        -> annotation validation. All remain advisory; no gameplay flags set.
        """
        # Regions: structural only
        regions = find_connected_regions(self.board)
        self.assertIsInstance(regions, list)
        self.assertGreater(len(regions), 0)
        for region in regions:
            self.assertIsInstance(region, dict)
            self.assertNotIn("verified", region)
            self.assertFalse(region.get("gameplay_verified"))
            self.assertFalse(region.get("game_taps_enabled"))
            self.assertFalse(region.get("live_execution_allowed"))

        # Occupancy: provisional
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 3)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Planning gate: evidence-gated, zero eligible on incomplete report
        incomplete_report = {
            "results": [],
            "board_snapshot_id": "sha256:" + "c" * 64,
            "capture_session_id": "synthetic-offline-not-a-game-capture",
            "captured_at": "2026-12-17T04:00:00+00:00",
            "timestamp_identified": True,
        }
        planning_result = evaluate_planning(incomplete_report)
        self.assertIsInstance(planning_result, dict)
        self.assertEqual(planning_result.get("decision"), "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertEqual(planning_result.get("counts", {}).get("eligible_scenarios"), 0)
        self.assertFalse(planning_result.get("gameplay_verified", True))
        self.assertFalse(planning_result.get("game_taps_enabled", True))
        self.assertFalse(planning_result.get("actions_performed", True))
        self.assertFalse(planning_result.get("planning_evidence_verified", True))

        # Annotation validation: accepted but remains advisory (does not unlock planning)
        ok, errors = validate_annotation(self.synthetic_annotation)
        self.assertTrue(ok)
        self.assertEqual(errors, [])

        # Board not mutated
        self.assertEqual(self.board, self.original_board)

        # Global safety
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Fail-closed on malformed inputs
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions("not a board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            evaluate_planning("not a dict")
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(123)


if __name__ == "__main__":
    unittest.main()
