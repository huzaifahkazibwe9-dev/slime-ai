#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining region_lane_mapper.map_lane_regions
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms lane-region mapping remains advisory (gameplay_verified, game_taps_enabled,
planning_authorized, shooter_identity_verified and colour_mapping_verified remain false),
readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs. Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from region_graph import build_region_graph
from region_lane_mapper import map_lane_regions
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 board with a few distinct colour regions and empties."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-lane-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_synthetic_reachability():
    """Minimal synthetic reachability result with one exposed matching cell."""
    return {
        "results": [{
            "position_id": "synthetic-pos",
            "direction": "up",
            "scenarios": [{
                "target_colour": "red",
                "status": "candidate",
                "exposed_matching_cells": [
                    {"row": 0, "column": 0, "colour": "red"}
                ],
                "matching_tiles_behind_blocker": [],
                "lane_cells": [],
                "first_blocker": None,
            }],
        }]
    }


class RegionLaneMapperReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_board()
        self.original_board = copy.deepcopy(self.board)
        self.graph = build_region_graph(self.board)
        self.original_graph = copy.deepcopy(self.graph)
        self.reachability = _make_synthetic_reachability()
        self.original_reachability = copy.deepcopy(self.reachability)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = copy.deepcopy(self.board)
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain map_lane_regions -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure lane-region mapping
        result = map_lane_regions(self.board, self.graph, self.reachability)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("planning_authorized", True))
        self.assertFalse(result.get("shooter_identity_verified", True))
        self.assertFalse(result.get("colour_mapping_verified", True))
        self.assertEqual(result.get("grid_size"), [35, 35])
        self.assertGreaterEqual(result.get("mapped_positions", 0), 1)
        self.assertGreaterEqual(result.get("mapped_cell_references", 0), 1)
        self.assertTrue(result["checks"]["region_coordinate_grid_matches_board"])

        # Source inputs not mutated by mapping
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.graph, self.original_graph)
        self.assertEqual(self.reachability, self.original_reachability)

        # 2. Chain to readiness assessment with incomplete evidence
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
        }
        audit_dict = {}  # incomplete evidence
        calibration_dict = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration_dict, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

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
        self.assertEqual(self.board, self.original_board)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            map_lane_regions(None, self.graph, self.reachability)
        with self.assertRaises((TypeError, ValueError)):
            map_lane_regions(self.board, None, self.reachability)
        with self.assertRaises((TypeError, ValueError)):
            map_lane_regions(self.board, self.graph, None)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
