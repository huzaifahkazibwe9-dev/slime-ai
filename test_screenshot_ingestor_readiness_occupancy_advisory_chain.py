#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining screenshot_ingestor.classify_rgb
and median_rgb to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
colour classification and median sampling remain advisory (no gameplay verification
claimed), readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest
from PIL import Image

from screenshot_ingestor import classify_rgb, median_rgb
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
        id="synth-screenshot-ingestor-1",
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


class ScreenshotIngestorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.tiny_img = Image.new("RGB", (5, 5), color=(100, 150, 200))
        self.original_img_size = self.tiny_img.size

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain screenshot colour classification / median -> readiness -> occupancy on pure synthetic data."""
        # 1. Colour classification remains advisory (pure label, no gameplay claims possible)
        label = classify_rgb((255, 0, 0))
        self.assertIsInstance(label, str)
        self.assertEqual(label, "red")
        label2 = classify_rgb([0, 255, 0])
        self.assertEqual(label2, "green")

        # Median sampling on in-memory image
        med = median_rgb(self.tiny_img, 2, 2)
        self.assertIsInstance(med, (list, tuple))
        self.assertEqual(len(med), 3)
        self.assertTrue(all(isinstance(c, int) for c in med))
        # Image not mutated (size unchanged)
        self.assertEqual(self.tiny_img.size, self.original_img_size)

        # 2. Chain to diagnostic readiness (empty evidence dicts)
        readiness = assess(
            self.state,
            {},  # audit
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
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb("not a sequence")
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb((255, 0))  # wrong length
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb((True, 0, 0))  # bool channel
        with self.assertRaises((TypeError, ValueError)):
            classify_rgb((float("nan"), 0, 0))  # non-finite

        with self.assertRaises((TypeError, ValueError)):
            median_rgb("not an image", 2, 2)
        with self.assertRaises((TypeError, ValueError)):
            median_rgb(self.tiny_img, True, 2)
        with self.assertRaises((TypeError, ValueError)):
            median_rgb(self.tiny_img, 0, 2)  # too close to edge
        with self.assertRaises((TypeError, ValueError)):
            median_rgb(self.tiny_img, 10, 2)  # out of bounds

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
