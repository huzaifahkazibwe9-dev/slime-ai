#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining decision_planner.plan_next_decision
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms plan_next_decision remains advisory (gameplay_verified, game_taps_enabled
and actions_performed remain false; ordinary_move_evidence_gated true), readiness
assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.
Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from decision_planner import plan_next_decision
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-dec-1", color="red", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class DecisionPlannerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_decision_planner_readiness_occupancy_advisory_chain(self):
        """Chain plan_next_decision -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and GAME_TAPS_ENABLED remains False.
        """
        # 1. Decision planner on synthetic state (advisory only)
        result = plan_next_decision(self.state)
        self.assertIsInstance(result, dict)
        self.assertTrue(result.get("ordinary_move_evidence_gated"))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("actions_performed", True))
        self.assertIsNone(result.get("powerup_advice"))
        # ordinary_move may be None without verified evidence; that is expected and advisory

        # Inputs not mutated by the planner
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(len(self.state.shooters), len(self.original_state.shooters))

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "decision_planner_advisory": True,
            "ordinary_move_evidence_gated": result.get("ordinary_move_evidence_gated"),
            "gameplay_verified": result.get("gameplay_verified"),
            "game_taps_enabled": result.get("game_taps_enabled"),
            "actions_performed": result.get("actions_performed"),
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

        # Inputs not mutated after full chain
        self.assertEqual(self.state.board, self.original_state.board)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            plan_next_decision(None)
        with self.assertRaises((TypeError, ValueError)):
            plan_next_decision(self.state, planning_report="not-a-dict")
        with self.assertRaises((TypeError, ValueError)):
            plan_next_decision(self.state, identity_audit=42)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
