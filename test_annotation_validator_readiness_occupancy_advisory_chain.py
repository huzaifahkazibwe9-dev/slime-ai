#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining annotation_validator.validate_annotation
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms annotation validation remains advisory (ok only with explicit human_confirmed=True
on synthetic data; never claims gameplay verification), readiness assessment stays
diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true
on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs.
Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from annotation_validator import validate_annotation
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-ann-1", color="red", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_synthetic_annotation():
    """Minimal valid synthetic annotation (human_confirmed=True but purely synthetic)."""
    return {
        "annotation_version": "1.0",
        "capture_session_id": "synthetic-offline-not-a-game-capture",
        "board_snapshot_id": "sha256:" + "c" * 64,
        "annotated_at": "2026-12-18T00:00:00+00:00",
        "annotator": "synthetic-offline-reviewer",
        "human_confirmed": True,
        "notes": "Purely synthetic offline fixture; not real human evidence.",
        "shooters": [
            {
                "id": "s1",
                "color": "red",
                "ammo": 4,
            }
        ],
    }


class AnnotationValidatorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.annotation = _make_synthetic_annotation()
        self.original_annotation = copy.deepcopy(self.annotation)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_annotation_validator_readiness_occupancy_advisory_chain(self):
        """Chain validate_annotation -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and GAME_TAPS_ENABLED remains False.
        """
        # 1. Annotation validator on synthetic annotation (advisory only)
        ok, errors = validate_annotation(self.annotation)
        self.assertTrue(ok, errors)
        self.assertEqual(errors, [])

        # Incomplete (missing confirmation) is advisory failure
        incomplete = copy.deepcopy(self.annotation)
        incomplete["human_confirmed"] = False
        ok_bad, errors_bad = validate_annotation(incomplete)
        self.assertFalse(ok_bad)
        self.assertTrue(any("human_confirmed" in e for e in errors_bad))

        # Inputs not mutated by the validator
        self.assertEqual(self.annotation, self.original_annotation)
        self.assertEqual(self.state.board, self.original_state.board)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "annotation_validator_advisory": True,
            "annotation_ok": ok,
            "annotation_errors": errors,
            "human_confirmed_synthetic": True,
            # deliberately incomplete — no verification flags that would unlock play
            "actual_firing_verified": False,
        }
        audit_dict = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # With 35x35 and valid state, diagnostic_ready can be true while still not play-ready
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))
        self.assertFalse(readiness["checks"].get("initial_occupancy_user_confirmed", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))  # provisional
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Inputs not mutated after full chain
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.annotation, self.original_annotation)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(123)
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(["not", "a", "dict"])
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, "not-a-dict", {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
