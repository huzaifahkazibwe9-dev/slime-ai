#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining multi_batch_planner.simulate_batch_schedule
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms simulate_batch_schedule remains advisory (live_execution_allowed and
gameplay_actions_performed remain false), readiness assessment stays diagnostic-only
(game_taps_enabled and autonomous_play_ready false, diagnostic_ready true when board
size is valid), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed
inputs. Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from multi_batch_planner import simulate_batch_schedule
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_records_and_batches():
    """Minimal valid shooter records and a single successful batch for offline testing."""
    records = [
        {"id": "A", "group_id": "A", "ammo": 1},
        {"id": "B", "group_id": "B", "ammo": 1},
    ]
    batches = [
        {"groups": ["A"], "shots": {"A": 1}},
        {"groups": ["B"], "shots": {"B": 1}},
    ]
    return records, batches


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-multibatch-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class MultiBatchPlannerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.records, self.batches = _make_synthetic_records_and_batches()
        self.original_records = copy.deepcopy(self.records)
        self.original_batches = copy.deepcopy(self.batches)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None

    def test_synthetic_multi_batch_planner_readiness_occupancy_advisory_chain(self):
        """Chain simulate_batch_schedule -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and GAME_TAPS_ENABLED remains False.
        """
        # 1. Multi-batch simulation on synthetic records (advisory only)
        result = simulate_batch_schedule(self.records, self.batches)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("timing_calibrated_to_game", True))
        self.assertIsInstance(result.get("schedule_valid"), bool)
        self.assertIsInstance(result.get("batch_reports"), list)
        self.assertGreaterEqual(result.get("batches_completed", 0), 0)

        # Source inputs not mutated
        self.assertEqual(self.records, self.original_records)
        self.assertEqual(self.batches, self.original_batches)
        self.assertEqual(self.state, self.original_state)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "multi_batch_planner_advisory": True,
            "schedule_valid": result.get("schedule_valid"),
            "batches_completed": result.get("batches_completed"),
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
        self.assertEqual(self.state, self.original_state)

        # 3. Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))  # provisional

        # Inputs not mutated
        self.assertEqual(self.records, self.original_records)
        self.assertEqual(self.batches, self.original_batches)
        self.assertEqual(self.state, self.original_state)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            simulate_batch_schedule(None, [])
        with self.assertRaises((TypeError, ValueError)):
            simulate_batch_schedule([], None)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
