#!/usr/bin/env python3
"""Synthetic offline advisory chain: dynamic board simulator lane inspection
to region graph to occupancy mask.

Chains dynamic_board_simulator.inspect_lane (which uses region_graph internally
when supplied) to occupancy_mask.build_occupancy_mask on pure in-memory
synthetic GameState data. Confirms advisory/structural outputs only, inputs
not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains
False, and fail-closed TypeError/ValueError on malformed inputs.

No private fixtures. Offline/advisory only. No gameplay taps.
"""

import copy
import unittest

from dynamic_board_simulator import inspect_lane
from game_state import GameState
from occupancy_mask import build_occupancy_mask
from region_graph import build_region_graph
import main


class DynamicBoardToOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            ["blue", None, "blue"],
            [None, "green", "green"],
        ]
        self.state = GameState(board=self.board)
        # Minimal synthetic shooter for inspect_lane
        self.state.shooters = {
            "left_1": type("Shooter", (), {
                "color": "red",
                "direction": "right",
                "x": 0,
                "y": 0,
                "ammo": 5,
            })()
        }

    def test_synthetic_dynamic_board_lane_to_occupancy_chain(self):
        """Chain inspect_lane to region_graph and occupancy_mask.
        Confirms advisory outputs, no mutation, provisional occupancy,
        GAME_TAPS_ENABLED remains False, fail-closed on bad inputs.
        """
        state_copy = copy.deepcopy(self.state)
        board_copy = copy.deepcopy(self.board)

        graph = build_region_graph(self.board)
        lane_result = inspect_lane(self.state, "left_1", graph=graph)
        self.assertIsInstance(lane_result, dict)
        self.assertIn("status", lane_result)
        self.assertFalse(lane_result.get("gameplay_verified", False))

        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.state.board, state_copy.board)
        self.assertEqual(self.board, board_copy)

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            inspect_lane(None, "left_1")
        with self.assertRaises((TypeError, ValueError)):
            inspect_lane(self.state, "")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_region_graph([[1, 2], [3]])

    def test_game_taps_remain_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
