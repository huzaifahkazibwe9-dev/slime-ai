#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining colour_mapping_auditor.audit
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
colour mapping audit remains advisory (gameplay_verified and gameplay_taps_enabled
remain false), readiness assessment stays diagnostic-only (game_taps_enabled and
autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy
provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False,
and fail-closed TypeError/ValueError on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from colour_mapping_auditor import audit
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
        id="synth-colour-1",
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


def _make_synthetic_board_data(size=35):
    """Minimal board_data dict for colour_mapping_auditor.audit."""
    board = _make_synthetic_board(size)
    # Simple synthetic RGB: red-ish for red labels, cyan-ish for cyan, blue-ish for blue
    raw_rgb = []
    for row in board:
        rgb_row = []
        for label in row:
            if label == "red":
                rgb_row.append([200, 20, 20])
            elif label == "blue":
                rgb_row.append([20, 20, 200])
            else:
                rgb_row.append([20, 200, 200])
        raw_rgb.append(rgb_row)
    return {
        "board": board,
        "raw_rgb": raw_rgb,
        "grid_size": [size, size],
    }


def _make_synthetic_shooter_data():
    return {
        "visible_shooters": [
            {
                "id": "synth-colour-1",
                "color": {
                    "name": "red",
                    "rgb": [200, 20, 20]
                }
            }
        ]
    }


def _make_synthetic_mapping_data():
    return {
        "mappings": {
            "synth-colour-1": {
                "board_colour": "red",
                "status": "candidate"
            }
        }
    }


class ColourMappingReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board_data = _make_synthetic_board_data()
        self.shooter_data = _make_synthetic_shooter_data()
        self.mapping_data = _make_synthetic_mapping_data()
        self.original_board_data = copy.deepcopy(self.board_data)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain colour mapping audit -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Colour mapping audit (advisory; never claims gameplay verification)
        report = audit(self.board_data, self.shooter_data, self.mapping_data)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertIn("warning", report)
        self.assertIn("board_colour_profiles", report)
        self.assertIn("results", report)

        # Inputs not mutated
        self.assertEqual(self.board_data, self.original_board_data)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "colour_mapping_advisory": True,
            "gameplay_verified": report["gameplay_verified"],
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration, identity, firing)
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
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            audit(None, self.shooter_data, self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(self.board_data, None, self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(self.board_data, self.shooter_data, None)
        with self.assertRaises((TypeError, ValueError)):
            audit("not-a-dict", self.shooter_data, self.mapping_data)
        # Missing required keys raise KeyError (fail-closed before side effects)
        with self.assertRaises((TypeError, ValueError, KeyError)):
            audit({}, self.shooter_data, self.mapping_data)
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
