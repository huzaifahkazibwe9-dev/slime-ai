#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for board_loader.load_board.

Uses only temporary synthetic JSON. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from board_loader import load_board
from occupancy_mask import build_occupancy_mask
import main


def _write_synthetic_fixtures(root: Path):
    """Create minimal valid temporary board + confidence JSON."""
    board = [["cyan", "red"], ["blue", "cyan"]]
    vision = {
        "grid_size": [2, 2],
        "board": board,
        "occupancy": {
            "mask": [[1, 1], [1, 1]],
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
        },
    }
    confidence = {
        "grid_size": [2, 2],
        "all_cells_preserved": True,
        "cells": [
            [
                {
                    "row": 0,
                    "column": 0,
                    "colour": "cyan",
                    "confidence": "requires_confirmation",
                    "is_boundary": True,
                },
                {
                    "row": 0,
                    "column": 1,
                    "colour": "red",
                    "confidence": "requires_confirmation",
                    "is_boundary": True,
                },
            ],
            [
                {
                    "row": 1,
                    "column": 0,
                    "colour": "blue",
                    "confidence": "requires_confirmation",
                    "is_boundary": True,
                },
                {
                    "row": 1,
                    "column": 1,
                    "colour": "cyan",
                    "confidence": "requires_confirmation",
                    "is_boundary": True,
                },
            ],
        ],
    }
    vision_path = root / "vision.json"
    confidence_path = root / "confidence.json"
    vision_path.write_text(json.dumps(vision))
    confidence_path.write_text(json.dumps(confidence))
    return vision_path, confidence_path, board


class BoardLoaderAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.vision_path, self.confidence_path, self.board = _write_synthetic_fixtures(
            self.root
        )
        self.original_board = copy.deepcopy(self.board)
        self.occupancy_board = [["cyan", None], [None, "cyan"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def tearDown(self):
        self.temp.cleanup()

    def test_synthetic_board_loader_advisory_chain(self):
        """Extend synthetic offline pipeline with load_board chained to
        occupancy_mask on pure temporary synthetic JSON.
        Confirms advisory result (game_taps_enabled, live_execution_allowed,
        gameplay_verified, verified, tile_removals_verified,
        board_transition_verified remaining False),
        inputs not mutated, occupancy provisional.
        No private fixtures. Offline/advisory only.
        """
        result = load_board(self.vision_path, self.confidence_path)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["width"], 2)
        self.assertEqual(result["height"], 2)
        self.assertEqual(result["board"], self.board)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["colour_classification_verified"])
        self.assertFalse(result["initial_occupancy_user_confirmed"])
        self.assertTrue(result["confidence_available"])

        # Source board not mutated
        self.assertEqual(self.board, self.original_board)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(result["game_taps_enabled"])

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed path or payload inputs.
        """
        with self.assertRaises(TypeError):
            load_board(None, self.confidence_path)
        with self.assertRaises(TypeError):
            load_board(42, self.confidence_path)
        with self.assertRaises(TypeError):
            load_board(self.vision_path, None)
        with self.assertRaises(TypeError):
            load_board(self.vision_path, True)

        # Malformed vision JSON
        bad_vision = self.root / "bad_vision.json"
        bad_vision.write_text(json.dumps({"grid_size": "not-a-list"}))
        with self.assertRaises(TypeError):
            load_board(bad_vision, self.confidence_path)

        bad_vision.write_text(json.dumps({"grid_size": [2, 2], "board": "not-list"}))
        with self.assertRaises(TypeError):
            load_board(bad_vision, self.confidence_path)

        # Valid structure but wrong dimensions
        bad_vision.write_text(
            json.dumps(
                {
                    "grid_size": [2, 3],
                    "board": [["cyan", "red"], ["blue", "cyan"]],
                    "occupancy": {"mask": [[1, 1], [1, 1]]},
                }
            )
        )
        with self.assertRaises(ValueError):
            load_board(bad_vision, self.confidence_path)

        # Safety remains false after failures
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
