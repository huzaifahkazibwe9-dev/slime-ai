#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining dynamic_board_simulator.simulate_dynamic_board
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic boards and GameState. Does not enable gameplay taps,
does not invent human labels, and does not depend on private Level 39 fixtures. Confirms
dynamic board simulation remains advisory (gameplay_verified, live_execution_allowed,
gameplay_actions_performed and game_taps_enabled remain false), readiness assessment stays
diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on
valid 35x35 state), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from dynamic_board_simulator import simulate_dynamic_board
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
    # Ensure some empties for occupancy
    
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining with a usable shooter."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-dyn-1",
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


class DynamicBoardSimulatorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain simulate_dynamic_board -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure dynamic board simulation (does not mutate source)
        report = simulate_dynamic_board(self.state, "synth-dyn-1", max_shots=2)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(report.get("gameplay_actions_performed", True))
        self.assertTrue(report.get("source_state_unchanged", False))
        self.assertTrue(report.get("source_state_integrity_checked", False))
        self.assertTrue(report.get("dynamic_regions_rebuilt_after_removal", False))
        self.assertIn("performance", report)
        self.assertIn("steps", report)
        self.assertIn("final_board", report)
        self.assertEqual(report.get("shooter_id"), "synth-dyn-1")

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.state.shooters["synth-dyn-1"].ammo, self.original_state.shooters["synth-dyn-1"].ammo)
        self.assertFalse(self.state.colour_mappings_verified)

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
            simulate_dynamic_board(None, "synth-dyn-1")
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board("not-a-state", "synth-dyn-1")
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, None)
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "")
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "unknown-shooter")
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "synth-dyn-1", max_shots=0)
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "synth-dyn-1", consume_state=1)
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
