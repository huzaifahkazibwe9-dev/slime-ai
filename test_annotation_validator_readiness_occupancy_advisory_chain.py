#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining annotation_validator.validate_annotation
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic annotation dicts and boards. Does not enable gameplay taps,
does not invent human labels, and does not depend on private Level 39 fixtures. Confirms
annotation validation remains advisory (never invents labels; incomplete annotations fail closed),
readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs. Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from annotation_validator import validate_annotation
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board with a few distinct regions and empties."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-annot-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_incomplete_annotation():
    """Synthetic incomplete annotation that must fail validation (no invented labels)."""
    return {
        "annotation_version": "1.0",
        "capture_session_id": "synth-session-01",
        "board_snapshot_id": "sha256:" + "a" * 64,
        "annotated_at": "2026-12-18T12:00:00+00:00",
        "annotator": "synthetic-test",
        "human_confirmed": False,  # deliberately not True
        "shooters": [],
    }


class AnnotationValidatorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.annotation = _make_incomplete_annotation()
        self.original_annotation = copy.deepcopy(self.annotation)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain validate_annotation -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure annotation validation on synthetic in-memory dict
        ok, errors = validate_annotation(self.annotation)
        self.assertFalse(ok)
        self.assertIsInstance(errors, list)
        self.assertGreater(len(errors), 0)
        self.assertTrue(any("human_confirmed" in e for e in errors))

        # Source annotation not mutated
        self.assertEqual(self.annotation, self.original_annotation)

        # 2. Chain to readiness assessment with incomplete evidence derived from validation
        audit_dict = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "annotation_validation_ok": ok,
            "annotation_error_count": len(errors),
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "annotation_validated": True,
        }
        readiness = assess(self.state, audit_dict, calibration_dict, identity_dict, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # State not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertFalse(self.state.colour_mappings_verified)

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 35)
        self.assertIn("mask", occupancy)
        self.assertIn("foreground_counts", occupancy)

        # Board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(42)
        with self.assertRaises((TypeError, ValueError)):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Still no taps
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
