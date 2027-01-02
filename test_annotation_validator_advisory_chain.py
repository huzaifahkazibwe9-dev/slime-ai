#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for annotation_validator.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from annotation_validator import validate_annotation
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=4, colour="cyan"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]


class AnnotationValidatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.valid_annotation = {
            "annotation_version": "1.0",
            "capture_session_id": "synthetic-offline-not-a-game-capture",
            "board_snapshot_id": "sha256:" + "a" * 64,
            "annotated_at": "2026-12-13T11:00:00+03:00",
            "annotator": "synthetic-offline-reviewer",
            "human_confirmed": True,
            "shooters": [
                {
                    "id": "s1",
                    "color": "cyan",
                    "ammo": 10,
                }
            ],
        }
        self.original_annotation = copy.deepcopy(self.valid_annotation)

    def test_synthetic_annotation_validator_advisory_chain(self):
        """Extend synthetic offline pipeline with annotation_validator.validate_annotation
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory validation (ok only with explicit human confirmation),
        inputs not mutated, occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        # Valid annotation with explicit confirmation
        ok, errors = validate_annotation(self.valid_annotation)
        self.assertTrue(ok, errors)
        self.assertEqual(errors, [])

        # Missing confirmation is advisory failure
        incomplete = copy.deepcopy(self.valid_annotation)
        incomplete["human_confirmed"] = False
        ok_bad, errors_bad = validate_annotation(incomplete)
        self.assertFalse(ok_bad)
        self.assertTrue(any("human_confirmed" in e for e in errors_bad))

        # Inputs are never mutated
        self.assertEqual(self.valid_annotation, self.original_annotation)
        self.assertEqual(self.board, self.original_board)

        # Chain board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 4)
        self.assertEqual(occupancy["height"], 4)

        # Fail-closed checks
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(123)
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(["not", "a", "dict"])
        with self.assertRaises((TypeError, ValueError)):
            validate_annotation(object())

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(occupancy.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
