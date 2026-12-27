#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining power-up inventory planning,
resource_manager mode control, and board_transition_auditor.

Uses only in-memory synthetic data. Does not enable gameplay taps, purchases,
or depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from powerups import PowerUpInventory, describe_power_up_use
from resource_manager import ResourceManager
from board_transition_auditor import audit_transition
import main


def _make_synthetic_board(size=3, colour="magenta"):
    """Minimal valid rectangular colour board (None = empty)."""
    return [[colour if (r + c) % 2 == 0 else None for c in range(size)] for r in range(size)]


class PowerUpsResourceTransitionAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.inventory = PowerUpInventory(
            gold=50,
            prices={"angel_slime": 30, "dragon_roar": 45},
            charges={"angel_slime": 1},
        )
        self.original_inventory = copy.deepcopy(self.inventory)
        self.before = _make_synthetic_board()
        self.after = _make_synthetic_board()
        self.after[1][1] = None  # one valid removal
        self.original_before = copy.deepcopy(self.before)
        self.original_after = copy.deepcopy(self.after)
        self.rm = ResourceManager()

    def test_synthetic_powerups_resource_transition_advisory_chain(self):
        """Chain power-up purchase plan and use description to resource mode
        control to board transition audit.

        Confirms purchase/use remain advisory (purchase_performed and
        game_action_performed False), PLAY mode blocked with PermissionError,
        transition report advisory only (valid with one removal, no gameplay
        flags claimed), inputs not mutated, GAME_TAPS_ENABLED remains False,
        and fail-closed TypeError/ValueError/PermissionError on malformed
        or disallowed inputs.
        """
        # Purchase plan is advisory only
        plan = self.inventory.purchase_plan("angel_slime")
        self.assertTrue(plan["eligible"])
        self.assertEqual(plan["reason"], "AFFORDABLE")
        self.assertFalse(plan["purchase_performed"])
        self.assertEqual(plan["gold"], 50)

        # Use description is advisory only
        use = describe_power_up_use("angel_slime", selected_colour="magenta")
        self.assertTrue(use["eligible"])
        self.assertEqual(use["selected_colour"], "magenta")
        self.assertFalse(use["game_action_performed"])
        self.assertEqual(use["effect"], "clear_pixels_matching_selected_circle_colour")

        # Resource mode stays safe; PLAY remains blocked
        status = self.rm.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertFalse(self.rm.game_taps_enabled)
        self.assertFalse(self.rm.can_process("PLAY"))

        with self.assertRaises(PermissionError):
            self.rm.set_mode("PLAY")

        # Transition advisory
        report = audit_transition(self.before, self.after)
        self.assertIsInstance(report, dict)
        self.assertTrue(report["valid"])
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["removed"], 1)
        self.assertEqual(report["added"], 0)
        # Explicit fail-closed safety flags
        self.assertIn("gameplay_verified", report)
        self.assertFalse(report["gameplay_verified"])
        self.assertIn("game_taps_enabled", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("board_transition_verified", report)
        self.assertFalse(report["board_transition_verified"])

        # Inputs not mutated
        self.assertEqual(self.inventory.gold, self.original_inventory.gold)
        self.assertEqual(self.inventory.prices, self.original_inventory.prices)
        self.assertEqual(self.before, self.original_before)
        self.assertEqual(self.after, self.original_after)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Fail-closed on malformed inputs
        with self.assertRaises((TypeError, ValueError)):
            describe_power_up_use(None, selected_colour="magenta")
        with self.assertRaises((TypeError, ValueError)):
            describe_power_up_use(123, selected_colour="magenta")
        with self.assertRaises((TypeError, ValueError)):
            self.rm.set_mode(None)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(None, self.after)
        with self.assertRaises((TypeError, ValueError)):
            audit_transition(self.before, "not-a-board")

        # Resource can still pause/resume safely
        paused = self.rm.pause()
        self.assertEqual(paused["mode"], "PAUSED")
        resumed = self.rm.resume()
        self.assertEqual(resumed["mode"], "IDLE")


if __name__ == "__main__":
    unittest.main()
