#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining conveyor_simulator to
readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
conveyor simulation remains advisory (simulation_only True; live_actions_performed
and live_taps_enabled remain False; no gameplay verification claimed), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs (type mismatches rejected
before side effects).
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from conveyor_simulator import ConveyorSimulator, SimulatorConfig, create_simulator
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
        id="synth-conveyor-1",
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


class ConveyorSimulatorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.config = SimulatorConfig(conveyor_capacity=4, storage_capacity=3, ticks_per_lap=5)
        self.records = [
            {"id": "s1", "group_id": "g1", "ammo": 2, "position": 0},
            {"id": "s2", "group_id": "g1", "ammo": 1, "position": 0},
        ]
        self.simulator = create_simulator(self.records, storage_occupied=0, config=self.config)
        self.colour_board = _make_synthetic_board()
        self.original_colour_board = copy.deepcopy(self.colour_board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain conveyor simulation report -> readiness.assess -> occupancy_mask on pure synthetic data."""
        # 1. Conveyor simulation remains advisory
        selected = self.simulator.select_group("g1")
        self.assertTrue(selected)
        self.simulator.tick(1)
        report = self.simulator.report()
        self.assertIsInstance(report, dict)
        self.assertTrue(report.get("simulation_only"))
        self.assertFalse(report.get("live_actions_performed", True))
        self.assertFalse(report.get("live_taps_enabled", True))
        self.assertFalse(report.get("timing_calibrated_to_game", True))
        self.assertFalse(report.get("failed", True))
        self.assertGreaterEqual(report.get("tick_count", 0), 1)

        # 2. Readiness stays diagnostic-only; feed simulator advisory status into audit
        audit = {
            "status": "advisory",
            "conveyor_simulation_advisory": True,
            "simulation_only": report["simulation_only"],
            "live_taps_enabled": report["live_taps_enabled"],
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
        # Create a fresh simulator solely for the no-mutation check on report()
        fresh = create_simulator(self.records, storage_occupied=0, config=self.config)
        original_events = list(fresh.events)
        original_tick = fresh.tick_count
        _ = fresh.report()
        self.assertEqual(fresh.events, original_events)
        self.assertEqual(fresh.tick_count, original_tick)

        self.assertEqual(self.colour_board, self.original_colour_board)
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Type mismatches and invalid configs are rejected before side effects."""
        with self.assertRaises((TypeError, ValueError)):
            create_simulator("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            create_simulator([{"id": "bad", "ammo": -1}])
        with self.assertRaises((TypeError, ValueError)):
            SimulatorConfig(conveyor_capacity=0)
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
