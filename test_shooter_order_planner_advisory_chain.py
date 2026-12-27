#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for shooter_order_planner.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask
from shooter_order_planner import plan_orders, prepare_groups
import main


def _shooter(shooter_id, colour="cyan", ammo=5, direction="top_down", lane=0, group_id=None):
    shooter = {
        "id": shooter_id,
        "direction": direction,
        "lane": lane,
        "colour": colour,
        "ammo": ammo,
    }
    if group_id is not None:
        shooter["group_id"] = group_id
    return shooter


class ShooterOrderPlannerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["cyan", "white", None],
            ["cyan", None, "white"],
        ]
        self.shooters = [
            _shooter("s1", "cyan", ammo=2),
            _shooter("s2", "white", ammo=2),
        ]

    def test_synthetic_shooter_order_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with shooter_order_planner.plan_orders
        chained to occupancy_mask on pure in-memory synthetic board and shooters.
        Confirms advisory report with gameplay_actions_performed remaining false,
        inputs not mutated, occupancy provisional (verified=False),
        and fail-closed TypeError/ValueError on invalid data. No private fixtures. Offline/advisory only.
        """
        board_copy = copy.deepcopy(self.board)
        shooters_copy = copy.deepcopy(self.shooters)

        plan = plan_orders(self.board, self.shooters)
        self.assertIsInstance(plan, dict)
        self.assertFalse(plan["gameplay_actions_performed"])
        self.assertFalse(plan["gameplay_verified"])
        self.assertFalse(plan["game_taps_enabled"])
        self.assertFalse(plan["live_execution_allowed"])
        self.assertIn("best_shooter_order", plan)
        self.assertIn("orders_evaluated", plan)
        self.assertGreaterEqual(plan["orders_evaluated"], 1)
        # Inputs not mutated
        self.assertEqual(self.board, board_copy)
        self.assertEqual(self.shooters, shooters_copy)

        # Chain to occupancy_mask
        occupancy = build_occupancy_mask(self.board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Fail-closed checks
        with self.assertRaises(TypeError):
            plan_orders("not-a-board", self.shooters)
        with self.assertRaises(TypeError):
            plan_orders(self.board, "not-a-list")
        with self.assertRaises(TypeError):
            plan_orders(None, self.shooters)
        with self.assertRaises(ValueError):
            plan_orders(self.board, [])
        with self.assertRaises(TypeError):
            plan_orders(self.board, self.shooters, conveyor_capacity=0)
        with self.assertRaises(TypeError):
            plan_orders(self.board, self.shooters, conveyor_capacity="five")

        # prepare_groups fail-closed
        with self.assertRaises(TypeError):
            prepare_groups(None)
        with self.assertRaises(ValueError):
            prepare_groups([])

        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(plan.get("gameplay_actions_performed", True))
        # No live flags claimed
        self.assertFalse(plan.get("live_execution_allowed", False))
        self.assertFalse(plan.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
