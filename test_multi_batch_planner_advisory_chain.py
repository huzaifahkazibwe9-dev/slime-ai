#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for multi_batch_planner.simulate_batch_schedule.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from multi_batch_planner import simulate_batch_schedule
from occupancy_mask import build_occupancy_mask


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


class MultiBatchPlannerAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.records, self.batches = _make_synthetic_records_and_batches()
        self.original_records = copy.deepcopy(self.records)
        self.original_batches = copy.deepcopy(self.batches)
        self.occupancy_board = [
            ["cyan", "cyan", None],
            [None, "cyan", None],
            [None, None, None],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_multi_batch_planner_advisory_chain(self):
        """Extend synthetic offline pipeline with simulate_batch_schedule
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (live_execution_allowed, gameplay_actions_performed,
        game_taps_enabled, gameplay_verified remain False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid data. No private fixtures.
        Offline/advisory only.
        """
        # Valid synthetic schedule produces advisory result
        result = simulate_batch_schedule(self.records, self.batches)
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result.get("timing_calibrated_to_game", True))
        self.assertIsInstance(result.get("schedule_valid"), bool)
        self.assertIsInstance(result.get("batch_reports"), list)
        self.assertGreaterEqual(result.get("batches_completed", 0), 0)

        # Source inputs not mutated
        self.assertEqual(self.records, self.original_records)
        self.assertEqual(self.batches, self.original_batches)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        # Occupancy is provisional; no verification claimed

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError before any simulation."""
        with self.assertRaises(TypeError):
            simulate_batch_schedule(None, self.batches)
        with self.assertRaises(TypeError):
            simulate_batch_schedule("not a list", self.batches)
        with self.assertRaises(TypeError):
            simulate_batch_schedule(self.records, None)
        with self.assertRaises(TypeError):
            simulate_batch_schedule(self.records, "not a list")
        with self.assertRaises(TypeError):
            simulate_batch_schedule(self.records, self.batches, storage_occupied="bad")
        with self.assertRaises(TypeError):
            simulate_batch_schedule(self.records, self.batches, allow_storage_reactivation="no")
        with self.assertRaises(TypeError):
            simulate_batch_schedule(self.records, self.batches, config="not a config")
        # Non-dict items inside lists
        with self.assertRaises(TypeError):
            simulate_batch_schedule([{"id": "A"}, "not a dict"], self.batches)
        with self.assertRaises(TypeError):
            simulate_batch_schedule(self.records, [{"groups": []}, 123])
