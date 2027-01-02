#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining dynamic_multi_batch.simulate_dynamic_multi_batch
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms simulate_dynamic_multi_batch remains advisory (evidence_verified,
live_execution_allowed, gameplay_actions_performed and game_taps_enabled remain
false), readiness assessment stays diagnostic-only (game_taps_enabled and
autonomous_play_ready false, diagnostic_ready true on valid 35x35 state),
occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED
remains False, and fail-closed TypeError/ValueError on malformed inputs.
Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from dynamic_multi_batch import simulate_dynamic_multi_batch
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
    shooter = Shooter(id="synth-dyn-1", color="red", ammo=3, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class DynamicMultiBatchReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.batches = [{"groups": ["synth-dyn-1"]}]
        self.original_batches = copy.deepcopy(self.batches)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None

    def test_synthetic_dynamic_multi_batch_readiness_occupancy_advisory_chain(self):
        """Chain simulate_dynamic_multi_batch -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and GAME_TAPS_ENABLED remains False.
        """
        # 1. Dynamic multi-batch simulation on synthetic state (advisory only)
        result = simulate_dynamic_multi_batch(self.state, self.batches)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertTrue(result.get("source_state_unchanged", False))
        self.assertIsInstance(result.get("status"), str)
        self.assertIsInstance(result.get("schedule_valid"), bool)

        # Source inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            self.state.shooters["synth-dyn-1"].ammo,
            self.original_state.shooters["synth-dyn-1"].ammo,
        )
        self.assertEqual(self.batches, self.original_batches)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "dynamic_multi_batch_advisory": True,
            "status": result.get("status"),
            "schedule_valid": result.get("schedule_valid"),
            "simulation_complete": result.get("simulation_complete"),
            "live_execution_allowed": result.get("live_execution_allowed"),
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

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))  # provisional

        # Inputs not mutated after full chain
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(self.batches, self.original_batches)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_multi_batch(None, self.batches)
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_multi_batch(self.state, None)
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_multi_batch(self.state, self.batches, allow_storage_reactivation="yes")
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
