#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for level_loader.load_level
(screenshot observation mode).

Uses only temporary synthetic JSON observation and shooter payloads.
Does not enable gameplay taps and does not depend on private Level 39 fixtures.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from level_loader import load_level
from occupancy_mask import build_occupancy_mask
import main


class LevelLoaderAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.observation_path = self.root / "observation.json"
        self.shooter_path = self.root / "shooters.json"

        self.board = [
            ["cyan", "white", "cyan"],
            ["orange", "pink", "white"],
        ]
        self.original_board = copy.deepcopy(self.board)
        rgb = [
            [[10, 180, 230], [245, 245, 245], [10, 180, 230]],
            [[200, 120, 60], [240, 80, 220], [245, 245, 245]],
        ]
        observation = {
            "image_size": [300, 200],
            "grid_size": [3, 2],
            "bounds": [10, 10, 290, 190],
            "board": self.board,
            "raw_rgb": rgb,
            "counts": {"cyan": 2, "white": 2, "orange": 1, "pink": 1},
            "source_sha256": "a" * 64,
            "capture_session_id": "session-test-1",
            "captured_at": "2026-11-23T12:30:00+03:00",
            "snapshot_id": "sha256:" + "a" * 64,
            "board_snapshot_id": "sha256:" + "a" * 64,
            "gameplay_verified": False,
            "vision_classification_verified": False,
            "game_taps_enabled": False,
        }
        self.observation_path.write_text(json.dumps(observation))

        shooters = {
            "visible_shooters": [
                {
                    "id": "top_1",
                    "color": {"name": "white"},
                    "ammo": 40,
                    "screen_center": [50, 20],
                    "screen_box": [10, 5, 90, 35],
                    "bonded_ids": ["top_2"],
                    "verified": False,
                },
                {
                    "id": "top_2",
                    "color": {"name": "cyan"},
                    "ammo": 40,
                    "screen_center": [150, 20],
                    "screen_box": [110, 5, 190, 35],
                    "bonded_ids": ["top_1"],
                    "verified": False,
                },
            ],
        }
        self.shooter_path.write_text(json.dumps(shooters))

    def tearDown(self):
        self.temp.cleanup()

    def test_synthetic_level_loader_observation_advisory_chain(self):
        """Extend synthetic offline pipeline with load_level (observation mode)
        chained to occupancy_mask on pure temporary synthetic JSON.
        Confirms advisory GameState and audit with all verification/taps flags
        remaining False, inputs not mutated, occupancy provisional.
        No private fixtures. Offline/advisory only.
        """
        state, audit = load_level(
            level=1,
            observation_path=self.observation_path,
            shooter_path=self.shooter_path,
        )

        self.assertIsNotNone(state)
        self.assertEqual(state.level, 1)
        self.assertFalse(getattr(state, "game_taps_enabled", False))
        self.assertFalse(getattr(state, "gameplay_verified", False))

        # Audit is strictly advisory
        self.assertFalse(audit.get("gameplay_verified", True))
        self.assertFalse(audit.get("game_taps_enabled", True))
        self.assertFalse(audit.get("colour_truth_verified", True))
        self.assertFalse(audit.get("vision_occupancy_verified", True))
        self.assertFalse(audit.get("colour_classification_verified", True))
        self.assertFalse(audit.get("board_transition_verified", True))
        self.assertFalse(audit.get("shooter_positions_gameplay_verified", True))
        self.assertFalse(audit.get("initial_occupancy_confirmed", True))

        # Chain to occupancy_mask on the loaded board (provisional)
        occupancy = build_occupancy_mask(state.board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 2)
        self.assertEqual(occupancy.get("width"), 3)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original board data not mutated by the loader
        self.assertEqual(self.board, self.original_board)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_invalid_observation_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs for
        the observation path. Does not weaken existing checks.
        """
        with self.assertRaises(TypeError):
            load_level(level="1", observation_path=self.observation_path)
        with self.assertRaises(ValueError):
            load_level(level=0, observation_path=self.observation_path)
        with self.assertRaises(TypeError):
            load_level(level=1, observation_path=123, shooter_path=self.shooter_path)
        with self.assertRaises(TypeError):
            load_level(level=1, observation_path=self.observation_path, shooter_path=456)

        # Malformed observation payload
        bad_obs = self.root / "bad_obs.json"
        bad_obs.write_text(json.dumps({"grid_size": "not-a-list"}))
        with self.assertRaises((TypeError, ValueError)):
            load_level(
                level=1,
                observation_path=bad_obs,
                shooter_path=self.shooter_path,
            )

        # Safety still holds after rejections
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
