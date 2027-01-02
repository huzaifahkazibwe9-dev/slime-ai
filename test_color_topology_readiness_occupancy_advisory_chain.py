#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining color_topology.analyze_board
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms colour topology analysis remains advisory (gameplay_verified,
pixel_removal_verified and game_taps_enabled remain false), readiness
assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready
false, diagnostic_ready true on valid 35x35 state), occupancy provisional
(verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed inputs.
Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from color_topology import analyze_board
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 board with a few distinct colour regions."""
    board = [["cyan"] * size for _ in range(size)]
    # Create a small red component and a small blue component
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
    shooter = Shooter(id="synth-topo-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class ColorTopologyReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = copy.deepcopy(self.board)
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain analyze_board -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure topology analysis
        result = analyze_board(self.board)
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("grid_size"), [35, 35])
        self.assertEqual(result.get("total_cells"), 35 * 35)
        self.assertIn("components", result)
        self.assertGreater(len(result["components"]), 1)
        # Topology analysis must remain advisory
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("pixel_removal_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertTrue(result.get("checks", {}).get("all_cells_accounted_for", False))

        # Board input not mutated
        self.assertEqual(self.board, self.original_board)

        # 2. Chain to readiness with incomplete advisory dict derived from result
        firing = {
            "topology_component_count": len(result.get("components", [])),
            "topology_colours": list(result.get("colour_counts", {}).keys()),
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
            analyze_board(None)
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([])
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["a", "b"], ["c"]])  # non-rectangular
        with self.assertRaises((TypeError, ValueError)):
            analyze_board([["a", ""]])  # empty colour
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
