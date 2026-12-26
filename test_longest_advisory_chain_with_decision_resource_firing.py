#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → capacity_aware_evolving_planner → decision_planner.plan_next_decision → resource_manager.ResourceManager → firing_evaluator.evaluate_firing_target.

Extends the longest pure in-memory advisory chain with read-only firing path evaluation
on a synthetic incomplete GameState after resource-mode checks.
Confirms structural results only (found/cell/colour/distance; all gameplay flags remain False),
source state unchanged, no mutation of inputs, fail-closed on malformed inputs (TypeError/ValueError),
and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from conveyor_simulator import SimulatorConfig
from firing_evaluator import evaluate_firing_target, trace_firing_path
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


class LongestAdvisoryChainDecisionResourceFiringTests(unittest.TestCase):
    def test_decision_resource_firing_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior steps (structural only)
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
        self.assertTrue(decision.get("ordinary_move_evidence_gated", False))
        self.assertFalse(decision.get("gameplay_verified", True))
        self.assertFalse(decision.get("game_taps_enabled", True))
        self.assertFalse(decision.get("actions_performed", True))

        manager = ResourceManager()
        status = manager.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertTrue(manager.can_process("ANALYSE"))
        self.assertFalse(manager.can_process("PLAY"))
        self.assertFalse(status["game_taps_enabled"])
        with self.assertRaises(PermissionError):
            manager.set_mode("PLAY")
        self.assertEqual(manager.mode, Mode.ANALYSE)
        self.assertFalse(manager.game_taps_enabled)

        # New extension: read-only firing path evaluation on synthetic board
        # Entry from left of (0,0) going right should hit the red cell.
        entry_cell = (0, 0)
        direction = "right"
        firing_result = evaluate_firing_target(
            state,
            entry_cell=entry_cell,
            direction=direction,
            shooter_colour="red",
        )
        self.assertIsInstance(firing_result, dict)
        self.assertTrue(firing_result.get("found", False))
        self.assertEqual(firing_result.get("cell"), (0, 0))
        self.assertEqual(firing_result.get("colour"), "red")
        self.assertFalse(firing_result.get("gameplay_verified", True))
        self.assertFalse(firing_result.get("game_taps_enabled", True))
        self.assertFalse(firing_result.get("live_execution_allowed", True))
        self.assertFalse(firing_result.get("gameplay_actions_performed", True))

        # Also exercise the lower-level tracer
        trace = trace_firing_path(state, entry_cell, direction)
        self.assertTrue(trace.get("found", False))
        self.assertFalse(trace.get("gameplay_verified", True))
        self.assertFalse(trace.get("game_taps_enabled", True))

        # No mutation of source state or decision
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(decision.get("actions_performed", True))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_firing_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        with self.assertRaises(TypeError):
            evaluate_firing_target(None, (0, 0), "right")
        with self.assertRaises(TypeError):
            evaluate_firing_target(state, "not-a-cell", "right")
        with self.assertRaises(ValueError):
            evaluate_firing_target(state, (0, 0), "diagonal")
        with self.assertRaises(TypeError):
            evaluate_firing_target(state, (0, 0), "right", shooter_colour=123)
        # State unchanged after failed calls
        self.assertEqual(state.board, [["red", "cyan"], ["red", "cyan"]])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
