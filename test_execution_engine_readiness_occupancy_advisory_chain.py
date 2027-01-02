#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining execution_engine.run_dry_simulation
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human-reviewed labels, and does not depend on private Level 39 fixtures.
Confirms dry-run simulation remains advisory (evidence_verified, live_execution_allowed
and gameplay_actions_performed remain False; source_state_unchanged True; no gameplay
verification claimed), readiness diagnostic-only, occupancy provisional, inputs not
mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs
(type mismatches, invalid max_candidates, non-GameState rejected before side effects).
Offline/advisory scope only.
"""

import copy
import unittest

from execution_engine import run_dry_simulation
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_35x35_state():
    """Minimal valid 35×35 GameState with one accessible shooter and full occupancy."""
    size = 35
    board = [["cyan"] * size for _ in range(size)]
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(
        id="synth-exec-1",
        color="cyan",
        ammo=5,
        direction="up",
        accessible=True,
        revealed=True,
    )
    state.shooters[shooter.id] = shooter
    return state


class ExecutionEngineReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_35x35_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = copy.deepcopy(self.state.board)
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain run_dry_simulation -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure dry simulation
        report = run_dry_simulation(self.state)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("evidence_verified", True))
        self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(report.get("gameplay_actions_performed", True))
        self.assertTrue(report.get("source_state_unchanged", False))
        self.assertIn("status", report)
        self.assertIn("candidates_examined", report)
        self.assertIn("engine", report)
        # Source state not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            {k: v.ammo for k, v in self.state.shooters.items()},
            {k: v.ammo for k, v in self.original_state.shooters.items()},
        )

        # 2. Chain to readiness (diagnostic-only on valid 35×35)
        firing = {
            "actual_firing_verified": False,
            # no flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration_dict = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration_dict, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # With 35×35 full board and valid state, diagnostic_ready is true while still not play-ready
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))
        self.assertFalse(readiness["checks"].get("live_execution_path_implemented", True))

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
        """Confirm fail-closed TypeError/ValueError on malformed inputs before side effects."""
        with self.assertRaises((TypeError, ValueError)):
            run_dry_simulation(None)
        with self.assertRaises((TypeError, ValueError)):
            run_dry_simulation("not-a-state")
        with self.assertRaises((TypeError, ValueError)):
            run_dry_simulation(self.state, max_candidates=0)
        with self.assertRaises((TypeError, ValueError)):
            run_dry_simulation(self.state, max_candidates=-1)
        with self.assertRaises((TypeError, ValueError)):
            run_dry_simulation(self.state, max_candidates=True)
        with self.assertRaises((TypeError, ValueError)):
            run_dry_simulation(self.state, max_candidates=1.5)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, None, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")


if __name__ == "__main__":
    unittest.main()
