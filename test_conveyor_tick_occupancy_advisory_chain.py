#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining conveyor_simulator.create_simulator
/ select_group / tick / report to occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from conveyor_simulator import create_simulator, SimulatorConfig
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_shooters():
    return [
        {"id": "s1", "group_id": "g1", "ammo": 3, "position": 0},
        {"id": "s2", "group_id": "g1", "ammo": 2, "position": 1},
    ]


def _synthetic_board_from_report(report):
    """Derive a tiny synthetic board occupancy representation from the simulator report.
    This is structural only; it does not claim real conveyor-to-board mapping.
    """
    active = report.get("active_shooters", [])
    # Minimal 2x2 board that reflects presence of active shooters as occupied cells
    board = [
        ["cyan" if active else None, None],
        [None, "white" if len(active) > 1 else None],
    ]
    return board


class ConveyorTickOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.records = _make_synthetic_shooters()
        self.original_records = copy.deepcopy(self.records)

    def test_synthetic_conveyor_tick_occupancy_advisory_chain(self):
        """Chain create_simulator -> select_group -> tick -> report -> build_occupancy_mask
        on pure in-memory synthetic data.

        Confirms simulator state advances only as expected for the synthetic tick,
        occupancy is provisional (verified=False), inputs not mutated beyond the
        simulator's own records, GAME_TAPS_ENABLED remains False, and fail-closed
        TypeError/ValueError on malformed inputs.
        """
        sim = create_simulator(self.records, storage_occupied=0)
        self.assertIsNotNone(sim)

        # Select group so shooters become active, then advance one tick (synthetic)
        selected = sim.select_group("g1")
        self.assertTrue(selected)
        advanced = sim.tick(1)
        self.assertTrue(advanced)

        report = sim.report()
        self.assertIsInstance(report, dict)
        self.assertIn("active_shooters", report)
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("gameplay_verified", False))

        # Derive structural board and build occupancy
        board = _synthetic_board_from_report(report)
        occupancy = build_occupancy_mask(board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)

        # Original input records remain intact
        self.assertEqual(self.records, self.original_records)

        # Safety flag stays disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            create_simulator("not-a-list")
        with self.assertRaises((TypeError, ValueError, KeyError)):
            create_simulator([{"id": "x"}])  # missing required fields
        with self.assertRaises((TypeError, ValueError)):
            create_simulator([{"id": "x", "ammo": -1}])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Simulator itself rejects bad config
        with self.assertRaises(TypeError):
            create_simulator(self.records, config="bad")
        with self.assertRaises(ValueError):
            sim.tick(-1)


if __name__ == "__main__":
    unittest.main()
