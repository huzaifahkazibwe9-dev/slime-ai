#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining vision_validator.audit_data
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
vision validation remains advisory (vision_classification_verified,
gameplay_colour_mapping_verified and gameplay_taps_enabled remain false,
no gameplay verification claimed), readiness diagnostic-only, occupancy
provisional, inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from vision_validator import audit_data
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_vision_data():
    """Minimal valid synthetic vision data that passes audit_data."""
    return {
        "grid_size": [2, 2],
        "board": [
            ["white", "red"],
            ["cyan", "orange"]
        ],
        "raw_rgb": [
            [[255, 255, 255], [255, 0, 0]],
            [[0, 255, 255], [255, 128, 0]]
        ],
        "counts": {
            "white": 1, "red": 1, "cyan": 1, "orange": 1
        },
        "occupancy": {
            "initial_occupancy_user_confirmed": False
        }
    }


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
        id="synth-vision-validator-1",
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


class VisionValidatorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.data = _make_synthetic_vision_data()
        self.original_data = copy.deepcopy(self.data)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain vision validation -> readiness -> occupancy on pure synthetic data."""
        # 1. Vision audit remains advisory
        report = audit_data(self.data)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["passed"])
        self.assertFalse(report["vision_classification_verified"])
        self.assertFalse(report["gameplay_colour_mapping_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["initial_occupancy_user_confirmed"])
        self.assertEqual(report["valid_rgb_samples"], 4)
        self.assertIn("This audit checks data integrity", report["interpretation"])

        # Inputs not mutated
        self.assertEqual(self.data, self.original_data)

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
        self.assertFalse(self.state.colour_mappings_verified)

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
            audit_data(None)
        with self.assertRaises((TypeError, ValueError)):
            audit_data("not a dict")
        # Non-dict is rejected; invalid grid_size returns a failed report (does not raise)
        bad = copy.deepcopy(self.data)
        bad["grid_size"] = "bad"
        report = audit_data(bad)
        self.assertFalse(report["passed"])
        self.assertIn("Invalid grid_size", report["errors"])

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


if __name__ == "__main__":
    unittest.main()
