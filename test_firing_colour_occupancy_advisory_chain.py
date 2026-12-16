#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining firing_evaluator,
colour_mapping_auditor and occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from game_state import GameState
from firing_evaluator import evaluate_firing_target
from colour_mapping_auditor import audit
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state():
    return GameState(
        board=[
            ["cyan", "cyan", None],
            [None, "white", None],
            [None, None, "cyan"],
        ]
    )


def make_valid_mapping_inputs():
    board_data = {
        "grid_size": [2, 2],
        "board": [
            ["white", "cyan"],
            ["purple", "orange"],
        ],
        "raw_rgb": [
            [[255, 255, 255], [113, 212, 254]],
            [[232, 47, 245], [208, 128, 67]],
        ],
    }
    shooter_data = {
        "visible_shooters": [
            {"id": "top_1", "color": {"name": "white", "rgb": [240, 240, 240]}},
            {"id": "top_2", "color": {"name": "cyan", "rgb": [104, 195, 233]}},
        ]
    }
    mapping_data = {
        "mappings": {
            "top_1": {"board_colour": "white", "status": "visual_candidate"},
            "top_2": {"board_colour": "cyan", "status": "visual_candidate"},
        }
    }
    return board_data, shooter_data, mapping_data


class FiringColourOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_board = copy.deepcopy(self.state.board)
        self.board_data, self.shooter_data, self.mapping_data = make_valid_mapping_inputs()
        self.original_board_data = copy.deepcopy(self.board_data)
        self.original_shooters = copy.deepcopy(self.shooter_data)
        self.original_mappings = copy.deepcopy(self.mapping_data)
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_firing_colour_occupancy_advisory_chain(self):
        """Chain firing_evaluator.evaluate_firing_target to colour_mapping_auditor.audit
        to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data.

        Confirms advisory/structural outputs only (no gameplay flags claimed as true),
        inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED
        remains False, and fail-closed TypeError/ValueError on malformed inputs.
        Offline/advisory only. No private fixtures. No gameplay taps.
        """
        # 1. Firing evaluation (advisory)
        target = evaluate_firing_target(self.state, (0, 0), "right", shooter_colour="cyan")
        self.assertIsInstance(target, dict)
        self.assertIn("found", target)
        self.assertFalse(target.get("gameplay_verified", False))
        self.assertFalse(target.get("game_taps_enabled", False))
        # State board not mutated
        self.assertEqual(self.state.board, self.original_board)

        # 2. Colour mapping audit (advisory)
        report = audit(self.board_data, self.shooter_data, self.mapping_data)
        self.assertIsInstance(report, dict)
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertTrue(all(not item.get("verified", True) for item in report.get("results", [])))
        # Inputs not mutated
        self.assertEqual(self.board_data, self.original_board_data)
        self.assertEqual(self.shooter_data, self.original_shooters)
        self.assertEqual(self.mapping_data, self.original_mappings)

        # 3. Occupancy mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            evaluate_firing_target("not-a-state", (0, 0), "right")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_firing_target(self.state, (0, 0), "invalid-direction")
        with self.assertRaises((TypeError, ValueError)):
            evaluate_firing_target(self.state, "bad-cell", "right")

        with self.assertRaises((TypeError, ValueError)):
            audit("not a dict", self.shooter_data, self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(self.board_data, "not a dict", self.mapping_data)

        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([["cyan", True]])  # invalid cell


if __name__ == "__main__":
    unittest.main()
