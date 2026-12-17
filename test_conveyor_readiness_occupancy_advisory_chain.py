#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining conveyor_simulator.create_simulator
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms conveyor simulation remains advisory (simulation_only true, live
actions and taps disabled), readiness assessment stays diagnostic-only,
occupancy is provisional, inputs are not mutated, GAME_TAPS_ENABLED remains
False, and fail-closed TypeError/ValueError on malformed inputs.
"""

import copy
import unittest

from game_state import GameState, Shooter
from conveyor_simulator import create_simulator, SimulatorConfig
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-conv-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class ConveyorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.records = [
            {"id": "s1", "group_id": "g1", "ammo": 2, "selected": False},
            {"id": "s2", "group_id": "g1", "ammo": 1, "selected": False},
        ]
        self.original_records = copy.deepcopy(self.records)
        self.config = SimulatorConfig(conveyor_capacity=5, storage_capacity=5, ticks_per_lap=5)
        self.occupancy_board = [
            ["cyan", None, "red"],
            [None, "blue", None],
            ["cyan", None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_conveyor_readiness_occupancy_advisory_chain(self):
        """Chain conveyor simulation to readiness to occupancy on pure in-memory synthetic data.

        Confirms simulation is advisory (simulation_only true, live actions/taps false),
        readiness remains diagnostic-only (game_taps_enabled and autonomous_play_ready
        false, diagnostic_ready true), occupancy provisional (verified=False),
        inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
        TypeError/ValueError on malformed inputs.
        """
        # 1. Conveyor simulation (advisory only)
        sim = create_simulator(self.records, storage_occupied=0, config=self.config)
        self.assertFalse(sim.failed)
        conv_report = sim.report()
        self.assertTrue(conv_report["simulation_only"])
        self.assertFalse(conv_report["live_actions_performed"])
        self.assertFalse(conv_report["live_taps_enabled"])
        self.assertFalse(conv_report["timing_calibrated_to_game"])
        self.assertEqual(self.records, self.original_records)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "conveyor_simulation_advisory": True,
            "tick_count": conv_report.get("tick_count", 0),
            "conveyor_occupied": conv_report.get("conveyor_occupied", 0),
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
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            create_simulator(None)
        with self.assertRaises((TypeError, ValueError)):
            create_simulator("not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            create_simulator([{"id": "", "ammo": 1}])
        with self.assertRaises((TypeError, ValueError)):
            create_simulator([{"id": "s", "ammo": -1}])
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")

        # No mutations after failed calls
        self.assertEqual(self.state.board, self.original_state_board)
        self.assertEqual(self.records, self.original_records)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
