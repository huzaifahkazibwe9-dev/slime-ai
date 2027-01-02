#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining solver.simulate_shot
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
shot simulation remains advisory/simulator-only (does not grant gameplay access
or verified labels), readiness diagnostic-only, occupancy provisional,
inputs not mutated beyond intended simulation side effects on a working copy,
GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from solver import simulate_shot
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
        id="synth-solver-1",
        color="red",
        ammo=3,
        direction="up",
        x=1,
        y=35,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class SolverReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain simulate_shot -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Shot simulation on a working copy (simulator mutates board/ammo by design)
        # Clear a vertical path of empty cells so the shot can reach a matching pixel.
        sim_state = copy.deepcopy(self.state)
        for y in range(35):
            sim_state.board[y][1] = None
        sim_state.board[1][1] = "red"
        sim_state.shooters["synth-solver-1"].x = 1
        sim_state.shooters["synth-solver-1"].y = 35
        sim_state.shooters["synth-solver-1"].direction = "up"
        result = simulate_shot(sim_state, "synth-solver-1")
        self.assertTrue(result.fired)
        self.assertTrue(result.removed)
        self.assertEqual(result.position, (1, 1))
        self.assertIsNone(sim_state.board[1][1])
        self.assertEqual(sim_state.shooters["synth-solver-1"].ammo, 2)
        # Original readiness state is untouched
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            self.state.shooters["synth-solver-1"].ammo,
            self.original_state.shooters["synth-solver-1"].ammo,
        )

        # 2. Chain to diagnostic-only readiness (on original, unmodified state)
        audit = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "shooter_capture_provenance_verified": False,
        }
        calibration = {}
        identity = {}
        firing = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(readiness.get("game_taps_enabled", False))
        self.assertFalse(readiness.get("gameplay_verified", False))
        self.assertFalse(readiness.get("live_execution_allowed", False))

        # 3. Occupancy mask remains provisional
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated beyond intentional sim_state shot
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flag
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(result, "gameplay_verified", False))
        self.assertFalse(getattr(result, "game_taps_enabled", False))

    def test_fail_closed_on_malformed_inputs(self):
        """simulate_shot and assess fail closed on malformed inputs."""
        with self.assertRaises(TypeError):
            simulate_shot("not-a-state", "synth-solver-1")
        with self.assertRaises(TypeError):
            simulate_shot(None, "synth-solver-1")
        with self.assertRaises(TypeError):
            simulate_shot(self.state, None)
        with self.assertRaises(TypeError):
            simulate_shot(self.state, 123)
        with self.assertRaises(TypeError):
            simulate_shot(self.state, True)
        with self.assertRaises(TypeError):
            simulate_shot(self.state, "")
        with self.assertRaises(TypeError):
            simulate_shot(self.state, "   ")

        # Unknown shooter returns non-fired result (not exception)
        unknown = simulate_shot(self.state, "unknown-id")
        self.assertFalse(unknown.fired)
        self.assertFalse(unknown.removed)

        # assess fail-closed
        with self.assertRaises(TypeError):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, "not-dict", {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, "not-dict", {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, {}, "not-dict", {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, {}, {}, "not-dict")

        # occupancy fail-closed
        with self.assertRaises(TypeError):
            build_occupancy_mask("not-a-board")
        with self.assertRaises(ValueError):
            build_occupancy_mask([])
        with self.assertRaises(TypeError):
            build_occupancy_mask([["red"], "bad-row"])

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_no_ammo_and_blocked_paths_remain_advisory(self):
        """Zero ammo and colour-blocked shots stay advisory with no gameplay flags."""
        state = copy.deepcopy(self.state)
        state.shooters["synth-solver-1"].ammo = 0
        result = simulate_shot(state, "synth-solver-1")
        self.assertFalse(result.fired)
        self.assertFalse(result.removed)
        self.assertIn("ammunition", result.reason.lower())

        state2 = copy.deepcopy(self.state)
        # Put a blue blocker between shooter and red target along the path
        state2.shooters["synth-solver-1"].x = 1
        state2.shooters["synth-solver-1"].y = 35
        state2.shooters["synth-solver-1"].direction = "up"
        # Ensure row just above shooter path has a non-matching colour
        state2.board[34][1] = "blue"
        result2 = simulate_shot(state2, "synth-solver-1")
        self.assertFalse(result2.removed)
        self.assertFalse(getattr(result2, "gameplay_verified", False))
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
