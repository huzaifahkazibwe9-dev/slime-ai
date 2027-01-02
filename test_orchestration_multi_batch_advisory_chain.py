#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for orchestration.run_multi_batch_diagnostic.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from orchestration import run_multi_batch_diagnostic
from game_state import GameState, Shooter
from occupancy_mask import build_occupancy_mask
import main


class OrchestrationMultiBatchAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.minimal_state = GameState(
            board=[["red", None], [None, "blue"]],
            shooters={
                "s1": Shooter(
                    id="s1",
                    color="red",
                    ammo=3,
                    direction="up",
                    x=0,
                    y=1,
                    revealed=True,
                    accessible=True,
                )
            },
            conveyor=[],
            storage=[],
        )

    def test_synthetic_orchestration_multi_batch_advisory_chain(self):
        """Extend synthetic offline pipeline with orchestration.run_multi_batch_diagnostic
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report with evidence_verified/live_execution_allowed/
        gameplay_actions_performed/game_taps_enabled remaining false,
        source_state_unchanged True, inputs not mutated, occupancy provisional,
        and fail-closed TypeError on non-GameState (ValueError on invalid max_candidates
        is captured as diagnostic error status). No private fixtures. Offline/advisory only.
        """
        state = self.minimal_state
        state_copy = copy.deepcopy(state)

        report = run_multi_batch_diagnostic(state)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report.get("source_state_unchanged", False))
        self.assertIn("status", report)
        self.assertIn("candidate_count", report)
        self.assertEqual(state.board, state_copy.board)
        self.assertEqual(
            state.shooters["s1"].ammo, state_copy.shooters["s1"].ammo
        )

        # Chain to occupancy_mask on an independent synthetic board
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Fail-closed checks
        with self.assertRaises(TypeError):
            run_multi_batch_diagnostic("not-a-state")
        with self.assertRaises(TypeError):
            run_multi_batch_diagnostic(None)

        # Invalid max_candidates is caught inside and returned as error status
        bad = run_multi_batch_diagnostic(state, max_candidates=0)
        self.assertEqual(bad["status"], "MULTI_BATCH_DIAGNOSTIC_ERROR")
        self.assertFalse(bad["evidence_verified"])
        self.assertFalse(bad["live_execution_allowed"])
        self.assertFalse(bad["gameplay_actions_performed"])
        self.assertFalse(bad["game_taps_enabled"])

        bad_bool = run_multi_batch_diagnostic(state, max_candidates=True)
        self.assertEqual(bad_bool["status"], "MULTI_BATCH_DIAGNOSTIC_ERROR")

        # Confirm global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
