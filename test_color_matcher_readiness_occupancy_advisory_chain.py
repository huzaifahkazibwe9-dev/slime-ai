#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining color_matcher.build_color_match_report
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms colour-match report remains advisory (confirmed_targets,
gameplay_colour_mapping_verified and game_taps_enabled remain false),
readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready
false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs. Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from color_matcher import build_color_match_report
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
    shooter = Shooter(id="synth-cm-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_synthetic_board_data():
    """Minimal in-memory board_data with raw_rgb for color_matcher."""
    # 4x4 grid with distinct RGB clusters matching shooter colours approximately
    return {
        "raw_rgb": [
            [[255, 0, 0], [250, 10, 10], [0, 255, 0], [10, 10, 10]],
            [[240, 5, 5], [0, 0, 255], [20, 20, 20], [30, 30, 30]],
            [[0, 200, 0], [5, 5, 250], [40, 40, 40], [50, 50, 50]],
            [[100, 100, 100], [110, 110, 110], [120, 120, 120], [130, 130, 130]],
        ]
    }


def _make_synthetic_shooter_data():
    """Minimal in-memory shooter_data for color_matcher."""
    return {
        "visible_shooters": [
            {
                "id": "synth-cm-1",
                "color": {"name": "red", "rgb": [250, 10, 10]},
                "ammo": 5,
            },
            {
                "id": "synth-cm-2",
                "color": {"name": "blue", "rgb": [10, 10, 245]},
                "ammo": 2,
            },
        ]
    }


class ColorMatcherReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = copy.deepcopy(self.board)
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.board_data = _make_synthetic_board_data()
        self.original_board_data = copy.deepcopy(self.board_data)
        self.shooter_data = _make_synthetic_shooter_data()
        self.original_shooter_data = copy.deepcopy(self.shooter_data)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain build_color_match_report -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure colour-match report
        report = build_color_match_report(self.board_data, self.shooter_data)
        self.assertIsInstance(report, dict)
        self.assertIn("results", report)
        self.assertEqual(len(report["results"]), 2)
        self.assertFalse(report.get("confirmed_targets", True))
        self.assertFalse(report.get("gameplay_colour_mapping_verified", True))
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertIn("warning", report)
        self.assertEqual(report.get("board_dimensions"), [4, 4])

        # Inputs not mutated by colour matcher
        self.assertEqual(self.board_data, self.original_board_data)
        self.assertEqual(self.shooter_data, self.original_shooter_data)

        # 2. Chain to readiness assessment with incomplete evidence
        # Derive a minimal advisory dict from the colour-match report (incomplete by design)
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "colour_match_summary": {
                "confirmed_targets": report.get("confirmed_targets", False),
                "matching_method": report.get("matching_method"),
                "shooter_ids": [r.get("shooter_id") for r in report.get("results", [])],
            },
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration_dict = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration_dict, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # With 35x35 and valid state, diagnostic_ready can be true while still not play-ready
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
        self.assertEqual(self.board, self.original_board)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report(None, self.shooter_data)
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report(self.board_data, None)
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report({}, self.shooter_data)  # missing raw_rgb
        with self.assertRaises((TypeError, ValueError)):
            build_color_match_report(
                {"raw_rgb": [[[255, 0, 0]]]},
                {"visible_shooters": "not-a-list"},
            )
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
