#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → decision_planner.plan_next_decision → readiness_coordinator.assess.

Extends the longest pure in-memory advisory chain with readiness assessment
on a synthetic incomplete GameState.
Confirms structural results only (checks present, diagnostic flags false,
game_taps_enabled=False, autonomous_play_ready=False), source state unchanged,
all verification flags remain false, no mutation of inputs, fail-closed on
malformed inputs, and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from capacity_aware_evolving_planner import plan_capacity_aware_evolving_schedule
from decision_planner import plan_next_decision
from readiness_coordinator import assess as assess_readiness
from conveyor_simulator import SimulatorConfig
from game_state import GameState, Shooter
from powerups import PowerUpInventory
import main


def _make_synthetic_state():
    # Minimal incomplete state: small board with accessible shooter.
    board = [["red", "cyan"], ["red", "cyan"]]
    shooter = Shooter(
        id="synth-readiness-1",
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


class LongestAdvisoryChainReadinessTests(unittest.TestCase):
    def test_readiness_coordinator_advisory_extension(self):
        state = _make_synthetic_state()
        original_state = copy.deepcopy(state)
        original_board = copy.deepcopy(state.board)

        # Prior steps (structural references only)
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

        inventory = PowerUpInventory(gold=10, prices={"dragon_roar": 5}, charges={"dragon_roar": 1})
        decision_result = plan_next_decision(
            state,
            planning_report={"synthetic": True, "evidence_verified": False},
            identity_audit={"synthetic": True},
            candidate_report={"synthetic": True},
            snapshot_report={"synthetic": True},
            powerup_inventory=inventory,
        )
        self.assertIsInstance(decision_result, dict)
        self.assertFalse(decision_result.get("gameplay_verified", True))
        self.assertFalse(decision_result.get("game_taps_enabled", True))
        self.assertEqual(state.board, original_board)

        # New extension: readiness assessment on synthetic incomplete evidence
        readiness = assess_readiness(
            state,
            audit={"synthetic": True},  # missing user-confirmed flags
            calibration={"synthetic": True},
            identity={"synthetic": True},
            firing={"synthetic": True},
        )

        self.assertIsInstance(readiness, dict)
        self.assertIn("checks", readiness)
        self.assertIn("diagnostic_ready", readiness)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # Incomplete synthetic state should not be diagnostic-ready
        self.assertFalse(readiness.get("diagnostic_ready", True))
        # No live execution path
        self.assertFalse(readiness["checks"].get("live_execution_path_implemented", True))
        self.assertFalse(readiness["checks"].get("explicit_live_execution_opt_in", True))

        # No mutation of source
        self.assertEqual(state.board, original_state.board)
        self.assertEqual(len(state.shooters), len(original_state.shooters))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_readiness_fail_closed_on_malformed(self):
        state = _make_synthetic_state()
        with self.assertRaises(TypeError):
            assess_readiness("not-a-state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess_readiness(state, "not-a-dict", {}, {}, {})
        with self.assertRaises(TypeError):
            assess_readiness(state, {}, "not-a-dict", {}, {})
        with self.assertRaises(TypeError):
            assess_readiness(state, {}, {}, "not-a-dict", {})
        with self.assertRaises(TypeError):
            assess_readiness(state, {}, {}, {}, "not-a-dict")
        # State remains unchanged after failed calls
        self.assertEqual(state.board, [["red", "cyan"], ["red", "cyan"]])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
