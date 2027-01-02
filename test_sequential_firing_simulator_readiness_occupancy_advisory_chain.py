#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining sequential_firing_simulator
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
sequential firing simulation remains advisory (gameplay_actions_performed False;
original board unchanged; no gameplay verification claimed), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs (type mismatches and invalid
shooters/boards rejected before side effects).
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from sequential_firing_simulator import simulate_sequence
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
        id="synth-seq-1",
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


class SequentialFiringSimulatorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["cyan", "red", "cyan"],
            ["blue", "red", "green"],
            ["cyan", None, "red"],
        ]
        self.original_board = copy.deepcopy(self.board)
        self.shooters = [
            {
                "id": "s1",
                "direction": "top_down",
                "lane": 1,
                "colour": "red",
                "ammo": 2,
            }
        ]
        self.colour_board = _make_synthetic_board()
        self.original_colour_board = copy.deepcopy(self.colour_board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain sequential firing simulation -> readiness.assess -> occupancy_mask on pure synthetic data."""
        # 1. Sequential firing simulation remains advisory
        result = simulate_sequence(self.board, self.shooters)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertTrue(result.get("original_board_unchanged", False))
        self.assertGreaterEqual(result.get("shooters_simulated", 0), 1)
        self.assertIn("results", result)
        self.assertIn("final_board", result)

        # Confirm source board was not mutated
        self.assertEqual(self.board, self.original_board)

        # 2. Readiness stays diagnostic-only; feed simulation advisory status into audit
        audit = {
            "status": "advisory",
            "sequential_simulation_advisory": True,
            "gameplay_actions_performed": result["gameplay_actions_performed"],
            "original_board_unchanged": result["original_board_unchanged"],
        }
        readiness = assess(
            self.state,
            audit=audit,
            calibration={"status": "provisional"},
            identity={"status": "unverified"},
            firing={"status": "advisory"},
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertIn("diagnostic_ready", readiness)

        # 3. Occupancy mask is provisional
        occupancy = build_occupancy_mask(self.colour_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertIn("mask", occupancy)
        self.assertIn("foreground_total", occupancy)

        # 4. Inputs not mutated; safety flag remains False
        self.assertEqual(self.colour_board, self.original_colour_board)
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Type mismatches and invalid configs are rejected before side effects."""
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence("not-a-board", self.shooters)
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(self.board, "not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(self.board, [{"direction": "top_down", "lane": 0, "colour": "red", "ammo": -1}])
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence([[]], self.shooters)
        with self.assertRaises((TypeError, ValueError)):
            assess(
                "not-a-state",
                audit={},
                calibration={},
                identity={},
                firing={},
            )
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
