#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for execution_engine.run_dry_simulation.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from execution_engine import run_dry_simulation
from game_state import GameState, Shooter
from occupancy_mask import build_occupancy_mask
import main


class ExecutionEngineAdvisoryChainTests(unittest.TestCase):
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
        # Ensure conveyor_free allows groups

    def test_synthetic_execution_engine_advisory_chain(self):
        """Extend synthetic offline pipeline with execution_engine.run_dry_simulation
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report with evidence_verified/live_execution_allowed/
        gameplay_actions_performed remaining false, source_state_unchanged True,
        inputs not mutated, occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        state = self.minimal_state
        state_copy = copy.deepcopy(state)

        report = run_dry_simulation(state)
        self.assertIsInstance(report, dict)
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertIn("status", report)
        self.assertIn("candidates_examined", report)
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
            run_dry_simulation("not-a-state")
        with self.assertRaises(TypeError):
            run_dry_simulation(None)
        with self.assertRaises(ValueError):
            run_dry_simulation(state, max_candidates=0)
        with self.assertRaises(ValueError):
            run_dry_simulation(state, max_candidates=-1)
        with self.assertRaises(ValueError):
            run_dry_simulation(state, max_candidates=True)
        with self.assertRaises(ValueError):
            run_dry_simulation(state, max_candidates=1.5)

        # Confirm global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)
