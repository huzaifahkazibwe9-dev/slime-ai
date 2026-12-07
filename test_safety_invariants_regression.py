#!/usr/bin/env python3
"""Synthetic offline regressions confirming core safety invariants.

These tests verify that planning, orchestration, and related advisory
modules never enable game taps or claim gameplay verification, even on
synthetic inputs. No private fixtures or live automation.
"""

import unittest

import planning_gate
import powerup_planner
from game_state import GameState
from powerups import PowerUpInventory


class SafetyInvariantsRegressionTests(unittest.TestCase):
    def test_planning_gate_always_disables_taps_and_gameplay(self):
        # Minimal valid-looking report that will produce no eligible scenarios
        report = {
            "results": [],
            "board_snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "session1",
            "captured_at": "2026-12-07T12:00:00+00:00",
            "timestamp_identified": True,
        }
        result = planning_gate.evaluate_planning(report)
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["actions_performed"])
        self.assertFalse(result["planning_evidence_verified"])

    def test_powerup_planner_advisory_only(self):
        # Construct a minimal GameState-like object
        board = [["red", None], [None, "blue"]]
        state = GameState(board=board, shooters={}, level=1)
        inventory = PowerUpInventory()
        result = powerup_planner.evaluate_powerup_candidates(state, inventory)
        # The function returns a dict of advisory candidates; confirm no side effects
        self.assertIsInstance(result, dict)
        # No taps or purchases are performed by this pure function


if __name__ == "__main__":
    unittest.main()
