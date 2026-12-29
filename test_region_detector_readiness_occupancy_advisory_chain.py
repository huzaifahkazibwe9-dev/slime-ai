#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining region_detector.find_connected_regions
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic boards. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
region detection remains advisory (no verified/gameplay flags claimed on regions),
readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready
false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs. Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from region_detector import find_connected_regions
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board with a few distinct regions and empties."""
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
    shooter = Shooter(id="synth-region-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class RegionDetectorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", "cyan"],
            ["cyan", "blue", "blue"],
            ["green", "green", "red"],
        ]
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain find_connected_regions -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure region detection on synthetic in-memory board
        regions = find_connected_regions(self.board)
        self.assertIsInstance(regions, list)
        self.assertGreater(len(regions), 0)
        colours = [r["colour"] for r in regions]
        self.assertEqual(colours, ["red", "blue", "green", "red"])
        sizes = [r["size"] for r in regions]
        self.assertEqual(sizes, [2, 2, 2, 1])

        # No verification or gameplay flags on any region
        for r in regions:
            self.assertNotIn("verified", r)
            self.assertFalse(r.get("gameplay_verified"))
            self.assertFalse(r.get("game_taps_enabled"))
            self.assertFalse(r.get("live_execution_allowed"))
            self.assertIsInstance(r.get("size"), int)
            self.assertGreater(r["size"], 0)

        # Source board not mutated
        self.assertEqual(self.board, self.original_board)

        # 2. Chain to readiness assessment with incomplete evidence
        # Derive a minimal incomplete advisory dict from the region result
        audit_dict = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "region_count": len(regions),
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "region_detection_run": True,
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
            find_connected_regions(None)
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([])
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([["red"], "not-a-list"])
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([["red", "blue"], ["cyan"]])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([["red", 42]])  # non-string cell
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
