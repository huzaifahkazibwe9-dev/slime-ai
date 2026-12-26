#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule → decision_planner.plan_next_decision.

Extends the longest pure in-memory advisory chain with unified ordinary-move + power-up decision advice
on a synthetic incomplete GameState.
Confirms structural results only, source state unchanged, all verification flags remain false,
no mutation of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-dec-1",
        color="red",
        ammo=2,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class LongestAdvisoryChainDecisionTests(unittest.TestCase):
    def test_decision_planner_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior step reference: capacity-aware evolving schedule (structural only)
        config = SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4)
        cap_result = plan_capacity_aware_evolving_schedule(
            state,
            config=config,
            max_nodes=10,
            beam_width=5,
        )
        self.assertIsInstance(cap_result, dict)
        self.assertFalse(cap_result.get("evidence_verified", True))
        self.assertFalse(cap_result.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        # New extension: unified decision (ordinary + power-up advice)
        inventory = PowerUpInventory(gold=10, prices={"dragon_roar": 5}, charges={"dragon_roar": 1})
        result = plan_next_decision(
            state,
            planning_report={"synthetic": True, "evidence_verified": False},
            identity_audit={"synthetic": True},
            candidate_report={"synthetic": True},
            snapshot_report={"synthetic": True},
            powerup_inventory=inventory,
        )

        self.assertIsInstance(result, dict)
        self.assertIn("ordinary_move", result)
        self.assertIn("powerup_advice", result)
        self.assertTrue(result.get("ordinary_move_evidence_gated", False))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("actions_performed", True))
        # Power-up advice present but not executed
        self.assertIsNotNone(result.get("powerup_advice"))

        # No mutation of source
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_decision_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        with self.assertRaises(TypeError):
            plan_next_decision("not-a-state")
        with self.assertRaises(TypeError):
            plan_next_decision(state, planning_report="not-a-dict")
        with self.assertRaises(TypeError):
            plan_next_decision(state, powerup_inventory="not-inventory")
        # State remains unchanged after failed calls
        self.assertEqual(state.board, [["red", "cyan"], ["red", "cyan"]])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
