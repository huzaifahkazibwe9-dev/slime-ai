#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining edge_confidence.analyze_board
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic boards and GameState. Does not enable gameplay taps,
does not invent human labels, and does not depend on private Level 39 fixtures. Confirms
edge confidence analysis remains advisory (tile_removals_verified, board_transition_verified
and game_taps_enabled remain false; all_cells_preserved true), readiness assessment stays
diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on
valid 35x35 state), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from edge_confidence import analyze_board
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
    shooter = Shooter(id="synth-edge-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class EdgeConfidenceReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain analyze_board -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure edge confidence analysis
        report = analyze_board(self.board)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("tile_removals_verified", True))
        self.assertFalse(report.get("board_transition_verified", True))
        self.assertTrue(report.get("all_cells_preserved", False))
        self.assertEqual(report.get("total_cells"), 35 * 35)
        self.assertEqual(report.get("grid_size"), [35, 35])
        self.assertGreater(report.get("boundary_cells", 0), 0)
        self.assertGreater(report.get("interior_cells", 0), 0)

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)

        # 2. Derive incomplete advisory dict and chain to readiness
        audit_dict = {
            "annotation_validated": False,
            "annotation_error_count": 1,
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "annotation_validated": False,
        }
        readiness = assess(self.state, audit_dict, calibration_dict, identity_dict, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # State not mutated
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
            analyze_board(None)
        with self.assertRaises((TypeError, ValueError)):
            analyze_board("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([[]])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([[1, 2], [3, 4]])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["a", "b"], ["c"]])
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
