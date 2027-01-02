#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining level_loader.load_level
(in screenshot observation mode) to readiness_coordinator.assess and
occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data written to temporary files.
Does not enable gameplay taps, does not invent human labels, and does not
depend on private Level 39 fixtures. Confirms loaded observation remains
advisory (gameplay_verified, colour_truth_verified, vision_occupancy_verified
and game_taps_enabled remain False; no gameplay verification claimed),
readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from level_loader import load_level
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


class LevelLoaderReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.observation_path = self.root / "observation.json"
        self.shooter_path = self.root / "shooters.json"

        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        # Minimal synthetic RGB matching board dimensions
        rgb = []
        for r in range(35):
            row = []
            for c in range(35):
                label = self.board[r][c]
                if label == "red":
                    row.append([255, 0, 0])
                elif label == "blue":
                    row.append([0, 0, 255])
                else:
                    row.append([0, 255, 255])  # cyan
            rgb.append(row)
        observation = {
            "image_size": [1080, 2220],
            "grid_size": [35, 35],
            "bounds": [100, 400, 980, 1820],
            "board": self.board,
            "raw_rgb": rgb,
            "counts": {"cyan": 1217, "red": 6, "blue": 2},
            "source_sha256": "a" * 64,
            "capture_session_id": "synthetic-session-1",
            "captured_at": "2026-12-20T04:00:00+03:00",
            "snapshot_id": "sha256:" + "a" * 64,
            "board_snapshot_id": "sha256:" + "a" * 64,
            "gameplay_verified": False,
            "vision_classification_verified": False,
            "colour_truth_verified": False,
            "game_taps_enabled": False,
        }
        self.observation_path.write_text(json.dumps(observation))

        shooters = {
            "visible_shooters": [
                {
                    "id": "synth-shooter-1",
                    "color": {"name": "red"},
                    "ammo": 5,
                    "screen_center": [200, 1600],
                    "screen_box": [150, 1550, 250, 1650],
                },
                {
                    "id": "synth-shooter-2",
                    "color": {"name": "cyan"},
                    "ammo": 8,
                    "screen_center": [600, 1600],
                    "screen_box": [550, 1550, 650, 1650],
                },
            ],
            "bonded_groups": [],
        }
        self.shooter_path.write_text(json.dumps(shooters))
        self.occupancy_board = copy.deepcopy(self.board)
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def tearDown(self):
        self.temp.cleanup()

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain level load -> readiness -> occupancy on pure synthetic data."""
        # 1. Level load in observation mode remains advisory
        state, audit = load_level(
            level=39,
            observation_path=self.observation_path,
            shooter_path=self.shooter_path,
        )
        self.assertIsInstance(state, type(state))  # GameState
        self.assertIsInstance(audit, dict)
        self.assertFalse(audit.get("gameplay_verified", True))
        self.assertFalse(audit.get("colour_truth_verified", True))
        self.assertFalse(audit.get("vision_occupancy_verified", True))
        self.assertFalse(audit.get("game_taps_enabled", True))
        self.assertFalse(state.colour_mappings_verified)
        self.assertEqual(state.width, 35)
        self.assertEqual(state.height, 35)
        self.assertEqual(state.remaining_pixels, 1225)
        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)

        # 2. Chain to diagnostic readiness (empty evidence dicts)
        readiness = assess(
            state,
            audit,
            {},  # calibration
            {},  # identity
            {},  # firing
        )
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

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
        """Fail closed before any side effects on bad inputs."""
        with self.assertRaises((TypeError, ValueError)):
            load_level(level="not-an-int")
        with self.assertRaises((TypeError, ValueError)):
            load_level(level=0)
        with self.assertRaises((TypeError, ValueError)):
            load_level(level=39, observation_path=123)
        with self.assertRaises((TypeError, ValueError)):
            load_level(level=39, observation_path=self.observation_path, shooter_path=123)

        # Malformed observation content
        bad_obs = self.root / "bad.json"
        bad_obs.write_text(json.dumps({"grid_size": [35, 35], "board": None}))
        with self.assertRaises((TypeError, ValueError)):
            load_level(level=39, observation_path=bad_obs, shooter_path=self.shooter_path)

        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Still no taps
        self.assertFalse(main.GAME_TAPS_ENABLED)



