#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining shooter_order_planner.plan_orders
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms plan_orders remains advisory (gameplay_actions_performed remains false),
readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready
false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.
Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from shooter_order_planner import plan_orders, prepare_groups
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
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


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-sop-1", color="red", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class ShooterOrderPlannerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        # Small synthetic board for plan_orders (planner operates on list-of-lists boards)
        self.plan_board = [
            ["cyan", "white", None],
            ["cyan", None, "white"],
            [None, "cyan", "white"],
        ]
        self.plan_shooters = [
            _shooter("s1", "cyan", ammo=2, lane=0),
            _shooter("s2", "white", ammo=2, lane=1),
        ]
        self.original_plan_board = copy.deepcopy(self.plan_board)
        self.original_plan_shooters = copy.deepcopy(self.plan_shooters)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_shooter_order_planner_readiness_occupancy_advisory_chain(self):
        """Chain plan_orders -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and GAME_TAPS_ENABLED remains False.
        """
        # 1. Shooter order planner on synthetic board/shooters (advisory only)
        plan = plan_orders(self.plan_board, self.plan_shooters)
        self.assertIsInstance(plan, dict)
        self.assertFalse(plan.get("gameplay_actions_performed", True))
        self.assertIn("best_shooter_order", plan)
        self.assertIn("orders_evaluated", plan)
        self.assertGreaterEqual(plan["orders_evaluated"], 1)
        self.assertFalse(plan.get("game_taps_enabled", False))
        self.assertFalse(plan.get("gameplay_verified", False))

        # Inputs not mutated by the planner
        self.assertEqual(self.plan_board, self.original_plan_board)
        self.assertEqual(self.plan_shooters, self.original_plan_shooters)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "shooter_order_planner_advisory": True,
            "gameplay_actions_performed": plan.get("gameplay_actions_performed"),
            "orders_evaluated": plan.get("orders_evaluated"),
            "shooters_planned": plan.get("shooters_planned"),
            "gameplay_verified": plan.get("gameplay_verified", False),
            "game_taps_enabled": plan.get("game_taps_enabled", False),
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # With 35x35 and valid state, diagnostic_ready can be true while still not play-ready
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))  # provisional
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # State inputs not mutated after full chain
        self.assertEqual(self.state.board, self.original_state.board)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            plan_orders(None, self.plan_shooters)
        with self.assertRaises((TypeError, ValueError)):
            plan_orders(self.plan_board, None)
        with self.assertRaises((TypeError, ValueError)):
            plan_orders("not-a-board", self.plan_shooters)
        with self.assertRaises((TypeError, ValueError)):
            plan_orders(self.plan_board, "not-a-list")
        with self.assertRaises((TypeError, ValueError)):
            prepare_groups(None)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
