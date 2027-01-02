#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for dynamic_multi_batch.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from dynamic_multi_batch import simulate_dynamic_multi_batch
from game_state import GameState, Shooter
from occupancy_mask import build_occupancy_mask
import main


class DynamicMultiBatchAdvisoryChainTests(unittest.TestCase):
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
                )
            },
        )

    def test_synthetic_dynamic_multi_batch_advisory_chain(self):
        """Extend synthetic offline pipeline with dynamic_multi_batch.simulate_dynamic_multi_batch
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report with evidence_verified/live_execution_allowed/
        gameplay_actions_performed/game_taps_enabled remaining false,
        source_state_unchanged True, inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        state = self.minimal_state
        state_copy = copy.deepcopy(state)
        batches = [{"groups": ["s1"]}]
        batches_copy = copy.deepcopy(batches)

        report = simulate_dynamic_multi_batch(state, batches)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertTrue(report["source_state_integrity_checked"])
        self.assertIn("status", report)
        self.assertIn("simulation_complete", report)
        self.assertEqual(state.board, state_copy.board)
        self.assertEqual(
            state.shooters["s1"].ammo, state_copy.shooters["s1"].ammo
        )
        self.assertEqual(batches, batches_copy)

        # Chain to occupancy
        occupancy_board = [["red", "blue"], ["green", "yellow"]]
        occupancy = build_occupancy_mask(occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Fail-closed cases
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch("not-a-state", batches)
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, "not-a-list")
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(
                state, batches, allow_storage_reactivation="yes"
            )
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(
                state, batches, accessibility_resolver="not-callable"
            )
        with self.assertRaises(TypeError):
            simulate_dynamic_multi_batch(state, batches, config="bad")

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("gameplay_verified", True))


if __name__ == "__main__":
    unittest.main()
