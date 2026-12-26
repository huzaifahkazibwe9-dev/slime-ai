#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining color_topology.analyze_board
to region_graph.build_region_graph, readiness_coordinator.assess and
occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
topology and region analysis remain advisory (no gameplay verification claimed),
readiness diagnostic-only, occupancy provisional, inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from color_topology import analyze_board
from region_graph import build_region_graph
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
        id="synth-topology-1",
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


class ColorTopologyRegionReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain topology -> region graph -> readiness -> occupancy on pure synthetic data."""
        # 1. Colour topology remains advisory
        topology = analyze_board(self.board)
        self.assertIsInstance(topology, dict)
        self.assertIn("components", topology)
        self.assertFalse(topology.get("gameplay_verified", True))
        self.assertFalse(topology.get("pixel_removal_verified", True))
        self.assertFalse(topology.get("game_taps_enabled", True))

        # 2. Region graph remains structural/advisory
        region = build_region_graph(self.board)
        self.assertIsInstance(region, dict)
        self.assertIn("regions", region)
        self.assertFalse(region.get("gameplay_verified", True))
        self.assertFalse(region.get("game_taps_enabled", True))

        # 3. Readiness stays diagnostic-only
        readiness = assess(
            self.state,
            audit={"status": "advisory"},
            calibration={"status": "provisional"},
            identity={"status": "unverified"},
            firing={"status": "advisory"},
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # diagnostic_ready may be true on valid 35x35, but gameplay stays blocked
        self.assertIn("diagnostic_ready", readiness)

        # 4. Occupancy remains provisional
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.state.shooters, self.original_state.shooters)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Each stage rejects malformed inputs with TypeError/ValueError before side effects."""
        bad_boards = [
            None,
            "not-a-board",
            [],
            [["red", 1]],  # non-string
            [["red", ""]],  # empty label
            [["red"], ["blue", "green"]],  # non-rectangular
        ]

        for bad in bad_boards:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises((TypeError, ValueError)):
                    analyze_board(bad)
                with self.assertRaises((TypeError, ValueError)):
                    build_region_graph(bad)
                with self.assertRaises((TypeError, ValueError)):
                    build_occupancy_mask(bad)

        # Readiness rejects non-GameState
        with self.assertRaises(TypeError):
            assess(None, {}, {}, {}, {})


if __name__ == "__main__":
    unittest.main()
