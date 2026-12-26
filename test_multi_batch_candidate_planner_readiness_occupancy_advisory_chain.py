#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining
multi_batch_candidate_planner.plan_multi_batch_candidates to
readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic boards and GameState. Does not enable
gameplay taps, does not invent human labels, and does not depend on private
Level 39 fixtures. Confirms multi-batch candidate planning remains advisory
(evidence_verified, live_execution_allowed, gameplay_actions_performed and
game_taps_enabled remain false), readiness assessment stays diagnostic-only
(game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on
valid 35x35 state), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on
malformed inputs. Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from multi_batch_candidate_planner import plan_multi_batch_candidates
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board with a few distinct regions."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState with one accessible bonded group."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-mbc-1",
        color="cyan",
        ammo=3,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
        group_id="BG-synth-1",
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class MultiBatchCandidatePlannerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain plan_multi_batch_candidates -> readiness.assess -> occupancy; advisory only."""
        # 1. Run pure multi-batch candidate planning (does not mutate source)
        result = plan_multi_batch_candidates(self.state)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertTrue(result.get("source_state_unchanged", False))
        self.assertIsInstance(result.get("status"), str)
        self.assertIsInstance(result.get("candidate_count"), int)
        self.assertGreaterEqual(result.get("candidate_count", -1), 0)
        self.assertIn("best", result)

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            self.state.shooters["synth-mbc-1"].ammo,
            self.original_state.shooters["synth-mbc-1"].ammo,
        )
        self.assertFalse(self.state.colour_mappings_verified)
        self.assertEqual(self.state.remaining_pixels, 1225)

        # 2. Derive incomplete advisory dict and chain to readiness
        audit_dict = {
            "annotation_validated": False,
            "annotation_error_count": 1,
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "annotation_validated": False,
        }
        readiness = assess(
            self.state, audit_dict, calibration_dict, identity_dict, firing
        )
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(
            readiness["checks"].get("colour_mappings_gameplay_verified", True)
        )
        self.assertTrue(readiness["checks"].get("board_dimensions_35x35", False))

        # State still not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertFalse(self.state.colour_mappings_verified)

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 35)
        self.assertIn("mask", occupancy)
        self.assertIn("foreground_counts", occupancy)

        # Board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains False
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            plan_multi_batch_candidates(None)
        with self.assertRaises((TypeError, ValueError)):
            plan_multi_batch_candidates("not-a-state")
        with self.assertRaises((TypeError, ValueError)):
            plan_multi_batch_candidates(self.state, max_candidates=0)
        with self.assertRaises((TypeError, ValueError)):
            plan_multi_batch_candidates(self.state, max_candidates=-1)
        with self.assertRaises((TypeError, ValueError)):
            plan_multi_batch_candidates(self.state, config="not-a-config")
        with self.assertRaises((TypeError, ValueError)):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Still no taps
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
