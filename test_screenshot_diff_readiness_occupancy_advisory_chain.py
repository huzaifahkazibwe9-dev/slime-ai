#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining screenshot_diff.compare
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only temporary synthetic images and pure in-memory data. Does not enable
gameplay taps, does not invent human labels, and does not depend on private
Level 39 fixtures. Confirms screenshot comparison remains advisory
(actual_firing_verified and gameplay_access_enabled remain false), readiness
assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready
false, diagnostic_ready true on valid 35x35 state), occupancy provisional
(verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed inputs. Pure synthetic data only.
Offline/advisory only.
"""

import copy
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from screenshot_diff import compare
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
    shooter = Shooter(id="synth-diff-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class ScreenshotDiffReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        # Modest size that scales bounds within image (approx REFERENCE_SIZE / 5)
        self.size = (216, 444)
        self.before_path = self.root / "before.png"
        self.after_path = self.root / "after.png"
        Image.new("RGB", self.size, (100, 150, 200)).save(self.before_path)
        Image.new("RGB", self.size, (100, 150, 200)).save(self.after_path)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def tearDown(self):
        self.temp.cleanup()

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain compare -> readiness.assess -> occupancy; confirm advisory only."""
        before_copy = self.before_path.read_bytes()
        after_copy = self.after_path.read_bytes()

        # 1. Run pure screenshot comparison on synthetic identical images
        result = compare(self.before_path, self.after_path)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("actual_firing_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("gameplay_access_enabled", True))
        self.assertEqual(result.get("changed_cell_count"), 0)
        self.assertEqual(result.get("interpretation"), "candidate_visual_changes_only")

        # Image files not mutated
        self.assertEqual(self.before_path.read_bytes(), before_copy)
        self.assertEqual(self.after_path.read_bytes(), after_copy)

        # 2. Chain to readiness assessment with incomplete evidence
        # Derive a minimal incomplete advisory dict from the diff result
        audit_dict = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "shooter_capture_provenance_verified": False,
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": result.get("actual_firing_verified", False),
            "game_taps_enabled": False,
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
        self.assertFalse(occupancy.get("verified", True))  # provisional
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
            compare(123, self.after_path)
        with self.assertRaises((TypeError, ValueError)):
            compare(self.before_path, 42)
        with self.assertRaises((TypeError, ValueError)):
            compare(None, self.after_path)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)

        # Different image sizes
        other = self.root / "other.png"
        Image.new("RGB", (100, 100), (0, 0, 0)).save(other)
        with self.assertRaises(ValueError):
            compare(self.before_path, other)


if __name__ == "__main__":
    unittest.main()
