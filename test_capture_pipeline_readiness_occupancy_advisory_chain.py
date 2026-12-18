#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining capture_pipeline.load_capture_config
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure temporary synthetic JSON config and in-memory boards. Does not enable
gameplay taps, does not invent human labels, and does not depend on private Level 39
fixtures. Confirms capture config loading remains advisory (no gameplay_verified or
game_taps_enabled claimed), readiness assessment stays diagnostic-only
(game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on
valid 35x35 state), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on
malformed inputs. Pure synthetic data only. Offline/advisory only.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from capture_pipeline import load_capture_config
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 board with a few distinct colour regions and empties."""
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
    shooter = Shooter(id="synth-capture-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class CapturePipelineReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def tearDown(self):
        self.temp.cleanup()

    def _write_config(self, payload):
        path = self.root / "config.json"
        path.write_text(json.dumps(payload))
        return path

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain load_capture_config -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure capture config load on synthetic temporary JSON
        valid = {
            "panel_bounds": [10, 20, 800, 600],
            "capture_session_id": "synthetic-session-capture-001",
            "captured_at": "2026-12-18T10:00:00+00:00",
        }
        config_path = self._write_config(valid)
        original_bytes = config_path.read_bytes()

        result = load_capture_config(config_path)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["panel_bounds"], [10, 20, 800, 600])
        self.assertEqual(result["capture_session_id"], "synthetic-session-capture-001")
        self.assertEqual(result["captured_at"], "2026-12-18T10:00:00+00:00")
        # No gameplay verification claimed
        self.assertFalse(result.get("gameplay_verified", False))
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("evidence_verified", False))

        # Source file not mutated
        self.assertEqual(config_path.read_bytes(), original_bytes)

        # 2. Chain to readiness assessment with incomplete evidence
        # Derive a minimal incomplete advisory dict from the capture result
        audit_dict = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "capture_session_present": bool(result.get("capture_session_id")),
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "capture_config_loaded": True,
        }
        readiness = assess(self.state, audit_dict, calibration_dict, identity_dict, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Inputs not mutated after full chain
        self.assertEqual(self.state.board, self.original_state.board)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            load_capture_config(None)
        with self.assertRaises((TypeError, ValueError)):
            load_capture_config(123)
        bad_path = self._write_config({"panel_bounds": "not-a-list"})
        with self.assertRaises((TypeError, ValueError)):
            load_capture_config(bad_path)
        bad_path2 = self._write_config({"panel_bounds": [1, 2, 3], "capture_session_id": "x", "captured_at": "2026-01-01T00:00:00+00:00"})
        with self.assertRaises((TypeError, ValueError)):
            load_capture_config(bad_path2)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
