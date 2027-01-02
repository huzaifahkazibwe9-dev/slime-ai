#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining observation_region_audit.audit_observation
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
region audit remains advisory (colour_truth_verified, shooter_mapping_verified,
planning_authorized, gameplay_verified and game_taps_enabled remain false),
readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest
from collections import Counter

from observation_region_audit import audit_observation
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


def _make_synthetic_observation(size=35):
    """Minimal valid 35x35 observation dict with matching board / raw_rgb / counts."""
    board = _make_synthetic_board(size)
    # Matching RGB that classify_rgb maps back to the label
    colour_to_rgb = {
        "cyan": [0, 255, 255],
        "red": [255, 0, 0],
        "blue": [0, 0, 255],
    }
    raw_rgb = [[colour_to_rgb[cell][:] for cell in row] for row in board]
    counts = dict(Counter(c for row in board for c in row))
    digest = "a" * 64
    return {
        "image_size": [1200, 1200],
        "grid_size": [size, size],
        "bounds": [50, 50, 1150, 1150],
        "board": board,
        "raw_rgb": raw_rgb,
        "counts": counts,
        "source_sha256": digest,
        "snapshot_id": "sha256:" + digest,
        "board_snapshot_id": "sha256:" + digest,
        "gameplay_verified": False,
        "vision_classification_verified": False,
        "game_taps_enabled": False,
    }


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-observation-region-1",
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


class ObservationRegionAuditReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observation = _make_synthetic_observation()
        self.original_observation = copy.deepcopy(self.observation)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain region audit -> readiness -> occupancy on pure synthetic data."""
        # 1. Region audit remains advisory
        report = audit_observation(self.observation)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["total_cells"], 1225)
        self.assertEqual(report["grid_size"], [35, 35])
        self.assertFalse(report["colour_truth_verified"])
        self.assertFalse(report["shooter_mapping_verified"])
        self.assertFalse(report["planning_authorized"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(all(report["integrity_checks"].values()))
        self.assertIn("Regions are derived from provisional", report["interpretation"])

        # Observation not mutated
        self.assertEqual(self.observation["board"], self.original_observation["board"])
        self.assertEqual(self.observation["counts"], self.original_observation["counts"])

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
            audit_observation(None)
        with self.assertRaises((TypeError, ValueError)):
            audit_observation("not a dict")
        with self.assertRaises((TypeError, ValueError)):
            audit_observation({})
        bad = copy.deepcopy(self.observation)
        bad["gameplay_verified"] = True
        with self.assertRaises(ValueError):
            audit_observation(bad)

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
