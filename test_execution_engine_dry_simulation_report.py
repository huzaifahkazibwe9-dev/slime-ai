#!/usr/bin/env python3
"""Unit tests for execution_engine.run_dry_simulation_report.

Non-breaking advisory wrapper. Surfaces TypeError/ValueError as ok=False.
Synthetic offline fixtures only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import copy
import unittest

from execution_engine import run_dry_simulation, run_dry_simulation_report
from game_state import GameState, Shooter


class TestRunDrySimulationReport(unittest.TestCase):
    def make_state(self, board, shooters, conveyor=None):
        return GameState(
            board=board,
            shooters={item.id: item for item in shooters},
            conveyor=conveyor or [],
        )

    def test_valid_synthetic_success(self):
        state = self.make_state(
            [["red", "red"]],
            [Shooter("R", "red", 3, "right", -1, 0, accessible=True)],
        )
        report = run_dry_simulation_report(state)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["engine"], "single_batch_dry_run_v1")
        self.assertEqual(report["result"]["status"], "SIMULATED")
        self.assertEqual(report["result"]["best"]["pixels_removed"], 2)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying also carries the flags
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["live_execution_allowed"])

    def test_no_legal_batch_success(self):
        # No accessible shooters that can form a group within conveyor capacity
        state = self.make_state(
            [["red"]],
            [Shooter("R", "red", 1, "right", -1, 0, accessible=False)],
        )
        report = run_dry_simulation_report(state)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["status"], "NO_LEGAL_BATCH")
        self.assertIsNone(report["result"]["best"])
        self.assertFalse(report["game_taps_enabled"])

    def test_bad_state_type_error(self):
        report = run_dry_simulation_report("not a state")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Expected a GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_validation_failure_value_error(self):
        # Empty board fails validation
        state = GameState(board=[], shooters={})
        report = run_dry_simulation_report(state)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("GameState validation failed", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_bad_max_candidates_type_error(self):
        state = self.make_state(
            [["red"]],
            [Shooter("R", "red", 1, "right", -1, 0, accessible=True)],
        )
        report = run_dry_simulation_report(state, max_candidates=True)  # bool
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("max_candidates must be a positive integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_bad_max_candidates_value_error(self):
        state = self.make_state(
            [["red"]],
            [Shooter("R", "red", 1, "right", -1, 0, accessible=True)],
        )
        report = run_dry_simulation_report(state, max_candidates=0)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("max_candidates must be a positive integer", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_source_state_unchanged_and_flags(self):
        state = self.make_state(
            [["red", "red"]],
            [Shooter("R", "red", 3, "right", -1, 0, accessible=True)],
        )
        before = copy.deepcopy(state)
        report = run_dry_simulation_report(state)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"]["source_state_unchanged"])
        self.assertEqual(state.board, before.board)
        self.assertEqual(state.shooters["R"].ammo, before.shooters["R"].ammo)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_actions_performed"])

    def test_underlying_contract_unchanged(self):
        state = self.make_state(
            [["red", "red"]],
            [Shooter("R", "red", 3, "right", -1, 0, accessible=True)],
        )
        direct = run_dry_simulation(state)
        wrapped = run_dry_simulation_report(state)
        self.assertTrue(wrapped["ok"])
        # Compare key fields that should be identical (excluding any non-deterministic order if any)
        self.assertEqual(direct["status"], wrapped["result"]["status"])
        self.assertEqual(direct["candidates_examined"], wrapped["result"]["candidates_examined"])
        self.assertEqual(direct["best"]["pixels_removed"], wrapped["result"]["best"]["pixels_removed"])
        self.assertEqual(direct["source_state_unchanged"], wrapped["result"]["source_state_unchanged"])
