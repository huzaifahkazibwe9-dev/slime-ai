#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining calibrate_shooter_panel.create_preview
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data and a temporary synthetic image.
Does not enable gameplay taps, does not invent human labels, and does not
depend on private Level 39 fixtures. Confirms preview generation remains
advisory (returns metadata only; no verified flags or gameplay access claimed),
readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from calibrate_shooter_panel import create_preview
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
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


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-calib-1",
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


def _make_synthetic_image(tmp_path: Path):
    """Create a tiny synthetic RGB image for preview generation."""
    img = Image.new("RGB", (200, 150), color=(100, 150, 200))
    img_path = tmp_path / "synthetic_screenshot.png"
    img.save(img_path)
    return img_path


class CalibrateShooterPanelReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp_dir.cleanup)
        self.source = _make_synthetic_image(Path(self.tmp_dir.name))
        self.output = Path(self.tmp_dir.name) / "preview.png"

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain preview generation -> readiness -> occupancy on pure synthetic data."""
        # 1. Preview generation remains advisory (metadata only)
        result = create_preview(
            source=self.source,
            output=self.output,
            step=50,
            max_width=400,
        )
        self.assertIsInstance(result, dict)
        self.assertIn("source_size", result)
        self.assertIn("preview_size", result)
        self.assertIn("scale", result)
        self.assertTrue(self.output.is_file())
        # No verified or gameplay flags claimed
        self.assertNotIn("verified", result)
        self.assertNotIn("gameplay_ready", result)

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)

        # 2. Chain to diagnostic readiness (empty evidence dicts)
        readiness = assess(
            self.state,
            {},  # audit
            {},  # calibration
            {},  # identity
            {},  # firing
        )
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertIn("mask", occupancy)

        # Occupancy input not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail closed before side effects on bad inputs."""
        with self.assertRaises(TypeError):
            create_preview(source=None, output=self.output)
        with self.assertRaises(TypeError):
            create_preview(source=self.source, output=None)
        with self.assertRaises(ValueError):
            create_preview(source=self.source, output=self.output, step=5)
        with self.assertRaises(TypeError):
            assess(None, {}, {}, {}, {})
        with self.assertRaises(TypeError):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
