#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule → decision_planner.plan_next_decision → resource_manager.ResourceManager.

Extends the longest pure in-memory advisory chain with unified ordinary-move + power-up decision advice
followed by ResourceManager mode and can_process checks.
Confirms structural results only, source state unchanged, all verification flags remain false,
PLAY mode blocked, no mutation of inputs, fail-closed on malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
from resource_manager import Mode, ResourceManager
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


class LongestAdvisoryChainDecisionResourceTests(unittest.TestCase):
    def test_decision_planner_resource_manager_advisory_extension(self):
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

        # Unified decision (ordinary + power-up advice)
        inventory = PowerUpInventory(gold=10, prices={"dragon_roar": 5}, charges={"dragon_roar": 1})
        decision = plan_next_decision(
            state,
            planning_report={"synthetic": True, "evidence_verified": False},
            identity_audit={"synthetic": True},
            candidate_report={"synthetic": True},
            snapshot_report={"synthetic": True},
            powerup_inventory=inventory,
        )

        self.assertIsInstance(decision, dict)
        self.assertIn("ordinary_move", decision)
        self.assertIn("powerup_advice", decision)
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("gameplay_verified", True))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertFalse(decision.get("actions_performed", True))
        self.assertIsNotNone(decision.get("powerup_advice"))

        # New extension: ResourceManager after decision (advisory modes only)
        manager = ResourceManager()
        status = manager.status()
        self.assertEqual(status["mode"], "IDLE")
        self.assertFalse(status["game_taps_enabled"])
        self.assertFalse(manager.game_taps_enabled)

        # ANALYSE is permitted for advisory work
        status = manager.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertTrue(manager.can_process("ANALYSE"))
        self.assertFalse(manager.can_process("PLAY"))
        self.assertFalse(status["game_taps_enabled"])

        # PLAY remains blocked (safety gate)
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        self.assertEqual(manager.mode, Mode.ANALYSE)
        self.assertFalse(manager.game_taps_enabled)

        # No mutation of source state or decision
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(decision.get("actions_performed", True))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_resource_fail_closed_on_malformed(self):
        manager = ResourceManager()
        with self.assertRaises(TypeError):
            manager.set_mode(123)
        with self.assertRaises(ValueError):
            manager.set_mode("INVALID_MODE")
        with self.assertRaises(TypeError):
            manager.can_process(None)
        # Still safe after failed calls
        self.assertEqual(manager.mode, Mode.IDLE)
        self.assertFalse(manager.game_taps_enabled)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
