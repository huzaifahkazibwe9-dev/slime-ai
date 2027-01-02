#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining board_loader.load_board
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only temporary synthetic JSON and pure in-memory boards. Does not enable
gameplay taps, does not invent human labels, and does not depend on private
Level 39 fixtures. Confirms load_board result remains advisory
(game_taps_enabled, live_execution_allowed, gameplay_verified, verified,
 tile_removals_verified, board_transition_verified
remain False), readiness diagnostic-only, occupancy provisional, inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from board_loader import load_board
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _write_synthetic_fixtures(root: Path, size: int = 2):
    """Create minimal valid temporary board + confidence JSON."""
    board = [["cyan"] * size for _ in range(size)]
    if size >= 2:
        board[0][1] = "red"
        board[1][0] = "blue"
    mask = [[1] * size for _ in range(size)]
    cells = []
    for r in range(size):
        row = []
        for c in range(size):
            row.append(
                {
                    "row": r,
                    "column": c,
                    "colour": board[r][c],
                    "confidence": "requires_confirmation",
                    "is_boundary": True,
                }
            )
        cells.append(row)
    vision = {
        "grid_size": [size, size],
        "board": board,
        "occupancy": {
            "mask": mask,
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
        },
    }
    confidence = {
        "grid_size": [size, size],
        "all_cells_preserved": True,
        "cells": cells,
    }
    vision_path = root / "vision.json"
    confidence_path = root / "confidence.json"
    vision_path.write_text(json.dumps(vision))
    confidence_path.write_text(json.dumps(confidence))
    return vision_path, confidence_path, board


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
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
    shooter = Shooter(
        id="synth-board-loader-1",
        color="red",
        ammo=3,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class BoardLoaderReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.vision_path, self.confidence_path, self.loaded_board = _write_synthetic_fixtures(
            self.root
        )
        self.original_loaded_board = copy.deepcopy(self.loaded_board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def tearDown(self):
        self.temp.cleanup()

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain load_board -> readiness -> occupancy on pure synthetic data."""
        # 1. load_board result remains advisory
        result = load_board(self.vision_path, self.confidence_path)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["width"], 2)
        self.assertEqual(result["height"], 2)
        self.assertEqual(result["board"], self.loaded_board)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["colour_classification_verified"])
        self.assertFalse(result["initial_occupancy_user_confirmed"])
        self.assertTrue(result["confidence_available"])
        self.assertFalse(result.get("gameplay_verified", False))

        # Source board not mutated
        self.assertEqual(self.loaded_board, self.original_loaded_board)

        # 2. Readiness assessment stays diagnostic-only
        audit = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "shooter_capture_provenance_verified": False,
        }
        calibration = {}
        identity = {}
        firing = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", False))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        checks = readiness.get("checks", {})
        self.assertFalse(checks.get("colour_mappings_gameplay_verified", True))
        self.assertFalse(checks.get("live_gameplay_validation_complete", True))

        # State still not mutated
        self.assertEqual(self.state.board, self.original_state.board)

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
        with self.assertRaises(TypeError):
            load_board(None, self.confidence_path)
        with self.assertRaises(TypeError):
            load_board(42, self.confidence_path)
        with self.assertRaises(TypeError):
            load_board(self.vision_path, None)
        with self.assertRaises(TypeError):
            load_board(self.vision_path, True)

        bad_vision = self.root / "bad_vision.json"
        bad_vision.write_text(json.dumps({"grid_size": "not-a-list"}))
        with self.assertRaises(TypeError):
            load_board(bad_vision, self.confidence_path)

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
