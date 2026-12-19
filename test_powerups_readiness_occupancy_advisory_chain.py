#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining powerups.purchase_plan /
describe_power_up_use to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
power-up planning and use descriptions remain advisory (purchase_performed and
game_action_performed remain False; no gameplay verification claimed), readiness
diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed on malformed inputs (type mismatches rejected
before side effects).
Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from powerups import PowerUpInventory, describe_power_up_use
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
        id="synth-powerup-1",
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


class PowerUpsReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.inventory = PowerUpInventory(
            gold=100,
            prices={"magic_glove": 25, "dragon_roar": 40, "extra_tray": 10},
            charges={"magic_glove": 2},
            extra_tray_slots=1,
        )
        self.original_inventory = copy.deepcopy(self.inventory)
        self.colour_board = _make_synthetic_board()
        self.original_colour_board = copy.deepcopy(self.colour_board)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)

    def test_advisory_chain_preserves_safety_and_inputs(self):
        """Chain purchase_plan / describe_power_up_use -> readiness.assess -> occupancy_mask on pure synthetic data."""
        # 1. Power-up planning remains advisory
        plan = self.inventory.purchase_plan("magic_glove")
        self.assertIsInstance(plan, dict)
        self.assertTrue(plan.get("eligible"))
        self.assertEqual(plan.get("reason"), "AFFORDABLE")
        self.assertFalse(plan.get("purchase_performed", True))
        self.assertFalse(plan.get("gameplay_verified", False))

        use = describe_power_up_use(
            "magic_glove",
            board_circle={"row": 1, "column": 2, "visibility": "unseen"},
        )
        self.assertTrue(use.get("eligible"))
        self.assertFalse(use.get("game_action_performed", True))
        self.assertFalse(use.get("gameplay_verified", False))

        colour_use = describe_power_up_use("dragon_roar", selected_colour="cyan")
        self.assertTrue(colour_use.get("eligible"))
        self.assertFalse(colour_use.get("game_action_performed", True))

        # 2. Readiness stays diagnostic-only
        readiness = assess(
            self.state,
            audit={"status": "advisory"},
            calibration={"status": "provisional"},
            identity={"status": "unverified"},
            firing={"status": "advisory"},
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertIn("diagnostic_ready", readiness)

        # 3. Occupancy remains provisional
        occupancy = build_occupancy_mask(self.colour_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.inventory.gold, self.original_inventory.gold)
        self.assertEqual(self.inventory.prices, self.original_inventory.prices)
        self.assertEqual(self.inventory.charges, self.original_inventory.charges)
        self.assertEqual(self.colour_board, self.original_colour_board)
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.state.shooters, self.original_state.shooters)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError on malformed inputs before side effects."""
        with self.assertRaises(TypeError):
            describe_power_up_use(123)
        with self.assertRaises(TypeError):
            describe_power_up_use(None)
        with self.assertRaises(TypeError):
            describe_power_up_use(["magic_glove"])

        # Unknown name is advisory rejection
        unknown = describe_power_up_use("not_a_power_up")
        self.assertFalse(unknown["eligible"])
        self.assertEqual(unknown["reason"], "UNKNOWN_POWER_UP")

        # Invalid inventory
        bad = PowerUpInventory(gold=-1)
        plan = bad.purchase_plan("magic_glove")
        self.assertFalse(plan["eligible"])
        self.assertEqual(plan["reason"], "INVALID_RESOURCE_STATE")

        # Readiness and occupancy also fail closed
        with self.assertRaises((TypeError, ValueError)):
            assess(None, audit={}, calibration={}, identity={}, firing={})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["red"], "not-a-list"])

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertEqual(self.inventory.gold, self.original_inventory.gold)


if __name__ == "__main__":
    unittest.main()
