#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for palette_calibration.calibrate_palette.

Chains pure in-memory synthetic board/rgb/shooters to readiness_coordinator.assess
and occupancy_mask.build_occupancy_mask. Confirms calibration remains advisory
(provisional=True, gameplay_verified=False, game_taps_enabled=False), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs. No private fixtures used.
"""

import copy
import unittest

from palette_calibration import calibrate_palette
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_rgb(board):
    height, width = len(board), len(board[0])
    rgb = [[[200, 200, 200] for _ in range(width)] for _ in range(height)]
    for y, row in enumerate(board):
        for x, colour in enumerate(row):
            if colour == "red":
                rgb[y][x] = [220, 40, 40]
            elif colour == "blue":
                rgb[y][x] = [40, 80, 220]
            elif colour == "cyan":
                rgb[y][x] = [20, 200, 220]
    return rgb


def _make_synthetic_shooters():
    return [
        {
            "id": "synth-1",
            "color": {"name": "red", "rgb": [210, 50, 50]},
        },
        {
            "id": "synth-2",
            "color": {"name": "blue", "rgb": [50, 90, 210]},
        },
    ]


def _make_synthetic_state(board):
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-cal-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class PaletteCalibrationReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.rgb = _make_synthetic_rgb(self.board)
        self.original_rgb = copy.deepcopy(self.rgb)
        self.shooters = _make_synthetic_shooters()
        self.original_shooters = copy.deepcopy(self.shooters)
        self.state = _make_synthetic_state(self.board)

    def test_synthetic_calibration_remains_advisory_and_chains(self):
        reports = calibrate_palette(self.board, self.rgb, self.shooters)
        self.assertIsInstance(reports, list)
        self.assertEqual(len(reports), 2)
        for report in reports:
            self.assertTrue(report.get("provisional"))
            self.assertFalse(report.get("gameplay_verified", True))
            self.assertFalse(report.get("game_taps_enabled", True))
            self.assertIn("nearest", report)
            self.assertGreater(len(report["nearest"]), 0)

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.rgb, self.original_rgb)
        self.assertEqual(self.shooters, self.original_shooters)

        # Chain to readiness (diagnostic only)
        audit = {"gameplay_verified": False, "game_taps_enabled": False}
        readiness = assess(self.state, audit, {}, {}, {"actual_firing_verified": False})
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))

        # Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.board)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 35)

        # Global flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            calibrate_palette(None, self.rgb, self.shooters)
        with self.assertRaises((TypeError, ValueError)):
            calibrate_palette(self.board, "not-rgb", self.shooters)
        with self.assertRaises((TypeError, ValueError)):
            calibrate_palette(self.board, self.rgb, "not-list")
        with self.assertRaises((TypeError, ValueError)):
            calibrate_palette([[]], self.rgb, self.shooters)  # empty / shape mismatch
        with self.assertRaises((TypeError, ValueError)):
            calibrate_palette(self.board, self.rgb, [{"id": "bad"}])  # missing color.rgb

        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
