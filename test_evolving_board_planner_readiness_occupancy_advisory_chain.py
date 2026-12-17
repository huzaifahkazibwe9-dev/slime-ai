#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining evolving_board_planner.plan_evolving_board
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms plan_evolving_board remains advisory (evidence_verified, live_execution_allowed,
gameplay_actions_performed and game_taps_enabled remain false), readiness assessment
stays diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true when board size is valid), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs. Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from evolving_board_planner import plan_evolving_board
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-evolving-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class EvolvingBoardPlannerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None

    def test_synthetic_evolving_board_planner_readiness_occupancy_advisory_chain(self):
        """Chain plan_evolving_board -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and GAME_TAPS_ENABLED remains False.
        """
        # 1. Evolving board planning on synthetic state (advisory only)
        result = plan_evolving_board(self.state, max_nodes=10, beam_width=5)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertIn(result.get("status"), ("BOARD_SEQUENCE_FOUND", "PARTIAL_SEQUENCE", "NO_SEQUENCE"))
        self.assertIsInstance(result.get("sequence"), list)
        self.assertTrue(result.get("source_state_integrity_checked", False))
        self.assertFalse(result.get("full_level_complete", True))

        # Source state not mutated
        self.assertEqual(self.state, self.original_state)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "evolving_planner_advisory": True,
            "status": result.get("status"),
            "evidence_verified": result.get("evidence_verified"),
            "sequence_length": len(result.get("sequence") or []),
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
        self.assertEqual(self.state, self.original_state)

        # 3. Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))  # provisional

        # Inputs not mutated
        self.assertEqual(self.state, self.original_state)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            plan_evolving_board(None)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
