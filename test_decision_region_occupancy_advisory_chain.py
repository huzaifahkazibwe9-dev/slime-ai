#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining decision_planner.plan_next_decision
to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from region_detector import find_connected_regions
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


class DecisionRegionOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            [None, "cyan", "cyan"],
            [None, None, "blue"],
        ]
        self.state = GameState(
            board=self.board,
            shooters={
                "s1": Shooter(
                    id="s1",
                    color="red",
                    ammo=3,
                    direction="up",
                    x=0,
                    y=0,
                    revealed=True,
                )
            },
        )
        self.original_board = copy.deepcopy(self.state.board)

    def test_synthetic_decision_region_occupancy_advisory_chain(self):
        """Chain plan_next_decision to find_connected_regions and build_occupancy_mask
        on pure in-memory synthetic data.

        Confirms decision report is advisory only (gameplay_verified / game_taps_enabled /
        actions_performed remain False), regions are structural only, occupancy is
        provisional (verified=False), inputs are not mutated, GAME_TAPS_ENABLED remains
        False, and fail-closed TypeError/ValueError on malformed inputs.
        Pure in-memory synthetic data only. No private fixtures. Offline/advisory only.
        """
        # 1. Decision planner on synthetic GameState (evidence-gated, no actions)
        report = plan_next_decision(self.state)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["actions_performed"])
        self.assertTrue(report["ordinary_move_evidence_gated"])
        # Without verified provenance, ordinary move remains unavailable.
        self.assertIsNone(report.get("ordinary_move"))
        self.assertIsNone(report.get("powerup_advice"))

        # Optional power-up path still stays advisory
        inventory = PowerUpInventory()
        report_with_powerup = plan_next_decision(
            self.state, powerup_inventory=inventory
        )
        self.assertFalse(report_with_powerup["gameplay_verified"])
        self.assertFalse(report_with_powerup["game_taps_enabled"])
        self.assertFalse(report_with_powerup["actions_performed"])
        self.assertIsNotNone(report_with_powerup.get("powerup_advice"))

        # 2. Structural region detection on the same synthetic board
        regions = find_connected_regions(self.state.board)
        self.assertIsInstance(regions, list)
        self.assertGreaterEqual(len(regions), 1)
        colours = {r["colour"] for r in regions}
        self.assertIn("red", colours)
        for region in regions:
            self.assertIn("size", region)
            self.assertGreaterEqual(region["size"], 1)
            # Regions never claim gameplay verification
            self.assertFalse(region.get("gameplay_verified", False))
            self.assertFalse(region.get("verified", False))

        # 3. Occupancy mask (provisional, structural)
        occupancy = build_occupancy_mask(self.state.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertEqual(occupancy["width"], 3)
        self.assertEqual(occupancy["height"], 3)
        self.assertGreater(occupancy["foreground_total"], 0)
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_board)
        self.assertEqual(self.board, self.original_board)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            plan_next_decision(None)
        with self.assertRaises(TypeError):
            plan_next_decision("not-a-state")
        with self.assertRaises(TypeError):
            plan_next_decision({"board": self.original_board})
        with self.assertRaises(TypeError):
            plan_next_decision(self.state, planning_report="not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions(None)
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            find_connected_regions([[]])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
