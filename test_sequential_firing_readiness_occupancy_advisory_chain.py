#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining sequential_firing_simulator.simulate_sequence
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms the sequential simulation remains advisory (private copy, no gameplay
flags), readiness assessment stays diagnostic-only, occupancy is provisional,
inputs are not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
behaviour on malformed inputs.
"""

import copy
import unittest

from sequential_firing_simulator import simulate_sequence
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=6):
    """Minimal valid rectangular board for sequential simulation."""
    return [[ "red" if (r + c) % 2 == 0 else "blue" for c in range(size)] for r in range(size)]


def _make_synthetic_shooters():
    """Minimal valid shooter sequence (top-down, lane 0)."""
    return [
        {"direction": "top_down", "lane": 0, "colour": "red", "ammo": 2},
        {"direction": "top_down", "lane": 1, "colour": "blue", "ammo": 1},
    ]


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-seq-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class SequentialFiringReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.shooters = _make_synthetic_shooters()
        self.original_shooters = copy.deepcopy(self.shooters)
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = [
            ["cyan", None, "cyan"],
            [None, "red", None],
            ["cyan", None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_sequential_firing_readiness_occupancy_advisory_chain(self):
        """Chain sequential simulation to readiness assessment to occupancy mask
        on pure in-memory synthetic data.

        Confirms simulation uses private copy (original board unchanged),
        report is advisory, readiness remains diagnostic-only
        (game_taps_enabled and autonomous_play_ready false), occupancy
        provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED
        remains False, and fail-closed TypeError/ValueError on malformed inputs.
        """
        # 1. Sequential firing simulation (advisory, private copy)
        report = simulate_sequence(self.board, self.shooters)
        self.assertIsInstance(report, dict)
        self.assertGreaterEqual(report.get("shooters_simulated", 0), 1)
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.shooters, self.original_shooters)
        # Report itself carries no live-gameplay claims
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("live_execution_allowed", True))
        # (module does not set gameplay flags; we simply never claim them)

        # 2. Feed a derived incomplete firing dict into readiness (diagnostic only)
        firing = {
            "sequential_simulation_advisory": True,
            "shooters_simulated": report.get("shooters_simulated"),
            "total_shots_used": report.get("total_shots_used"),
            # deliberately incomplete — no verification flags
        }
        audit = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_state_board)

        # 3. Occupancy mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertIn("mask", occupancy)
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any mutation or side effects."""
        # Malformed inputs to simulate_sequence
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence("not-a-board", self.shooters)
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(self.board, "not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(self.board, [{"direction": "invalid"}])

        # Malformed state / dicts to assess
        with self.assertRaises(TypeError):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, "not-a-dict", {}, {}, {})

        # Malformed board to occupancy
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Inputs still unchanged
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.shooters, self.original_shooters)
        self.assertEqual(self.state.board, self.original_state_board)
        self.assertEqual(self.occupancy_board, self.original_occupancy)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
