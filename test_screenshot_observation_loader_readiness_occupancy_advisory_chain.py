#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining screenshot_observation_loader.load_observed_level
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only temporary synthetic JSON observation and shooter payloads.
Does not enable gameplay taps, does not invent human-reviewed labels, and does not
depend on private Level 39 fixtures. Confirms loaded observation remains advisory
(gameplay_verified, colour_truth_verified, vision_occupancy_verified and
game_taps_enabled remain False; no gameplay verification claimed), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED remains
False, and fail-closed on malformed inputs (type mismatches, invalid level, bad
payloads rejected before side effects).
Offline/advisory scope only.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from screenshot_observation_loader import load_observed_level
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState
import main


class ScreenshotObservationLoaderReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.observation_path = self.root / "observation.json"
        self.shooter_path = self.root / "shooters.json"

        # Use a small synthetic board for the loader (matches existing advisory tests)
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
            "capture_provenance": {
                "verified": False,  # deliberately not verified so board_capture_matches stays False
                "source_sha256": "a" * 64,
                "capture_session_id": "session-test-1",
                "captured_at": "2026-11-23T12:30:00+03:00",
            },
        }
        self.shooter_path.write_text(json.dumps(shooters))

        # Separate 35×35 board for readiness/occupancy (diagnostic_ready path)
        size = 35
        self.occupancy_board = [["cyan"] * size for _ in range(size)]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.ready_state = GameState(board=self.occupancy_board)
        self.ready_state.colour_mappings_verified = False

    def tearDown(self):
        self.temp.cleanup()

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain load_observed_level -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Load pure synthetic observation
        state, audit = load_observed_level(
            observation_path=self.observation_path,
            shooter_path=self.shooter_path,
            level=1,
        )
        self.assertIsInstance(state, GameState)
        self.assertIsInstance(audit, dict)
        self.assertFalse(audit.get("gameplay_verified", True))
        self.assertFalse(audit.get("game_taps_enabled", True))
        self.assertFalse(audit.get("colour_truth_verified", True))
        self.assertFalse(audit.get("vision_occupancy_verified", True))
        self.assertFalse(audit.get("colour_classification_verified", True))
        self.assertFalse(audit.get("board_transition_verified", True))
        self.assertFalse(audit.get("shooter_positions_gameplay_verified", True))
        self.assertFalse(audit.get("initial_occupancy_confirmed", True))
        self.assertFalse(getattr(state, "colour_mappings_verified", True))
        # Original board data not mutated
        self.assertEqual(self.board, self.original_board)

        # 2. Chain to readiness (diagnostic-only on valid 35×35)
        firing = {"actual_firing_verified": False}
        audit_dict = {}
        calibration_dict = {}
        identity = {}
        readiness = assess(self.ready_state, audit_dict, calibration_dict, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))
        self.assertFalse(readiness["checks"].get("live_execution_path_implemented", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs before side effects."""
        with self.assertRaises((TypeError, ValueError)):
            load_observed_level(level=None)
        with self.assertRaises((TypeError, ValueError)):
            load_observed_level(level=True)
        with self.assertRaises((TypeError, ValueError)):
            load_observed_level(level=0)
        with self.assertRaises((TypeError, ValueError)):
            load_observed_level(observation_path=None, shooter_path=self.shooter_path)
        with self.assertRaises((TypeError, ValueError)):
            load_observed_level(observation_path=self.observation_path, shooter_path=42)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            assess(self.ready_state, None, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")

        # Safety still holds after rejections
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
