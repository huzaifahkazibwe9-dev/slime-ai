#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining annotation_validator.validate_annotation
to planning_gate.evaluate_planning and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms a fully valid synthetic annotation remains advisory, planning stays
evidence-gated with zero eligible candidates, occupancy is provisional, inputs
are not mutated, GAME_TAPS_ENABLED remains False, and fail-closed behaviour
on malformed inputs.
"""

import copy
import unittest

from annotation_validator import validate_annotation
from planning_gate import evaluate_planning
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_annotation():
    """Minimal valid synthetic annotation (human_confirmed=True but purely synthetic)."""
    return {
        "annotation_version": "1.0",
        "capture_session_id": "synthetic-offline-not-a-game-capture",
        "board_snapshot_id": "sha256:" + "b" * 64,
        "annotated_at": "2026-12-17T04:00:00+00:00",
        "annotator": "synthetic-offline-reviewer",
        "human_confirmed": True,
        "notes": "Purely synthetic offline fixture; not real human evidence.",
        "shooters": [
            {
                "id": "s1",
                "color":  "red",
                "ammo": 5,
                "slot": 1,
            }
        ],
    }


def _make_synthetic_planning_report():
    """Incomplete evidence planning report (must keep planning gated)."""
    return {
        "level": 1,
        "board_dimensions": [2, 2],
        "same_board_state_confirmed": False,
        "capture_freshness": {"fresh": False},
        "board_snapshot_id": "sha256:" + "b" * 64,
        "capture_session_id": "synthetic-offline-not-a-game-capture",
        "captured_at": "2026-12-17T04:00:00+00:00",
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
                        "target_colour":  "red",
                        "status": "EXPOSED_MATCHING_RUN",
                        "exposed_matching_count": 1,
                        "confidence_eligible": False,
                        "planning_eligible": False,
                    }
                ],
            }
        ],
    }


class AnnotationPlanningOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.annotation = _make_synthetic_annotation()
        self.original_annotation = copy.deepcopy(self.annotation)
        self.planning_report = _make_synthetic_planning_report()
        self.original_planning = copy.deepcopy(self.planning_report)
        self.board = [
            [ "red", None],
            [None,  "red"],
        ]
        self.original_board = copy.deepcopy(self.board)

    def test_synthetic_annotation_planning_occupancy_advisory_chain(self):
        """Chain annotation validation to planning gate to occupancy mask
        on pure in-memory synthetic data.

        Confirms valid synthetic annotation is accepted but remains advisory
        (does not unlock planning or gameplay), planning result stays
        evidence-gated with zero eligible candidates and all safety flags
        false, occupancy provisional (verified=False), inputs not mutated,
        GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
        on malformed inputs.
        Pure in-memory synthetic data only. No private fixtures. Offline/advisory only.
        """
        # 1. Annotation validation accepts synthetic but does not claim gameplay
        ok, errors = validate_annotation(self.annotation)
        self.assertTrue(ok)
        self.assertEqual(errors, [])
        # Annotation itself carries no gameplay flags
        self.assertNotIn("gameplay_verified", self.annotation)
        self.assertNotIn("game_taps_enabled", self.annotation)

        # 2. Planning remains fully gated despite the annotation existing
        result = evaluate_planning(self.planning_report)
        self.assertIsInstance(result, dict)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertFalse(result["planning_evidence_verified"])
        self.assertEqual(result["decision"], "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertEqual(result["counts"]["eligible_scenarios"], 0)
        self.assertGreaterEqual(result["counts"]["scenarios_checked"], 1)

        # 3. Occupancy mask is provisional / structural only
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)
        self.assertGreater(occupancy["foreground_total"], 0)
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.annotation, self.original_annotation)
        self.assertEqual(self.planning_report, self.original_planning)
        self.assertEqual(self.board, self.original_board)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            validate_annotation(None)
        with self.assertRaises(TypeError):
            validate_annotation(42)
        with self.assertRaises(TypeError):
            evaluate_planning(None)
        with self.assertRaises(TypeError):
            evaluate_planning("not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Incomplete annotation is rejected (not accepted as valid)
        bad_ann = copy.deepcopy(self.annotation)
        bad_ann["human_confirmed"] = False
        ok_bad, errs = validate_annotation(bad_ann)
        self.assertFalse(ok_bad)
        self.assertTrue(any("human_confirmed" in e for e in errs))

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
