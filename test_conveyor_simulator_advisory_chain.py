#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for conveyor_simulator.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from conveyor_simulator import create_simulator, SimulatorConfig
from occupancy_mask import build_occupancy_mask
import main


class ConveyorSimulatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            {"id": "s1", "group_id": "g1", "ammo": 2, "selected": False},
            {"id": "s2", "group_id": "g1", "ammo": 1, "selected": False},
        ]
        self.config = SimulatorConfig(conveyor_capacity=5, storage_capacity=5, ticks_per_lap=5)

    def test_synthetic_conveyor_simulator_advisory_chain(self):
        """Extend synthetic offline pipeline with conveyor_simulator.create_simulator
        and report() chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report with simulation_only True, live_actions_performed/
        live_taps_enabled remaining false, inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        records_copy = copy.deepcopy(self.records)
        sim = create_simulator(self.records, storage_occupied=0, config=self.config)
        self.assertFalse(sim.failed)
        report = sim.report()
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["live_actions_performed"])
        self.assertFalse(report["live_taps_enabled"])
        self.assertFalse(report["timing_calibrated_to_game"])
        self.assertEqual(report["conveyor_occupied"], 0)
        self.assertEqual(self.records, records_copy)  # inputs not mutated

        # Chain to occupancy
        occupancy_board = [["red", None], [None, "blue"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])

        # Fail-closed checks
        with self.assertRaises(TypeError):
            create_simulator("not-a-list")
        with self.assertRaises(TypeError):
            create_simulator([1, 2, 3])  # not dicts
        with self.assertRaises(TypeError):
            create_simulator(self.records, storage_occupied="bad")
        with self.assertRaises(TypeError):
            create_simulator(self.records, config="bad")
        with self.assertRaises(TypeError):
            create_simulator(self.records, storage_occupied=-1)  # TypeError for negative? Wait, check code
        # Actually storage_occupied < 0 raises TypeError per the if condition

        # Invalid config
        with self.assertRaises(ValueError):
            SimulatorConfig(conveyor_capacity=0)
        with self.assertRaises(TypeError):
            SimulatorConfig(conveyor_capacity=True)
        with self.assertRaises(TypeError):
            SimulatorConfig(ticks_per_lap=1.5)

        # Shooter validation
        with self.assertRaises(TypeError):
            create_simulator([{"id": "", "ammo": 1}])
        with self.assertRaises(ValueError):
            create_simulator([{"id": "s", "ammo": -1}])

        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("live_taps_enabled", True))


if __name__ == "__main__":
    unittest.main()
