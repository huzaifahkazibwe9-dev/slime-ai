#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining edge_change_guard.inspect_edge_changes
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic boards. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
edge-change inspection remains advisory (board_transition_verified and
game_taps_enabled remain false), readiness assessment stays diagnostic-only
(game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on
valid 35x35 state), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on
malformed inputs. Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from edge_change_guard import inspect_edge_changes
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
    # Ensure some edge variation for inspection
    board[0][0] = "green"
    
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-edge-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class EdgeChangeGuardReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.previous = _make_synthetic_board()
        self.current = copy.deepcopy(self.previous)
        # Introduce a single edge change and one interior change
        self.current[0][1] = "yellow"  # edge
        self.current[5][5] = "magenta"  # interior
        self.original_previous = copy.deepcopy(self.previous)
        self.original_current = copy.deepcopy(self.current)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain inspect_edge_changes -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure edge-change inspection
        result = inspect_edge_changes(self.previous, self.current)
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertEqual(result.get("changed_cells"), 2)
        self.assertEqual(result.get("edge_changes"), 1)
        self.assertEqual(result.get("interior_changes"), 1)
        self.assertFalse(result.get("board_transition_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertEqual(result.get("status"), "INTERIOR_CHANGE_REQUIRES_VALIDATION")

        # Inputs not mutated
        self.assertEqual(self.previous, self.original_previous)
        self.assertEqual(self.current, self.original_current)

        # 2. Chain to readiness assessment with incomplete evidence
        # Derive a minimal incomplete advisory dict from the edge result
        audit_dict = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "board_transition_verified": result.get("board_transition_verified", False),
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "edge_change_status": result.get("status"),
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
            inspect_edge_changes(None, self.current)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(self.previous, None)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([], self.current)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([[]], self.current)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes([[1]], self.current)  # invalid cell type
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
