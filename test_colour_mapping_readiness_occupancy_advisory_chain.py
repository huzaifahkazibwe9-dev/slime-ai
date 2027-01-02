#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining colour_mapping_auditor.audit
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms colour mapping audit remains advisory (gameplay_verified and
gameplay_taps_enabled remain false, results[].verified false), readiness
assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready
false, diagnostic_ready true), occupancy provisional (verified=False), inputs
not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/
ValueError on malformed inputs.
"""

import copy
import unittest

from colour_mapping_auditor import audit
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_colour_inputs():
    """Minimal valid synthetic board, shooters and mappings for audit."""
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


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-colour-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class ColourMappingReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board_data, self.shooter_data, self.mapping_data = _make_synthetic_colour_inputs()
        self.original_board = copy.deepcopy(self.board_data)
        self.original_shooters = copy.deepcopy(self.shooter_data)
        self.original_mappings = copy.deepcopy(self.mapping_data)
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_colour_mapping_readiness_occupancy_advisory_chain(self):
        """Chain colour mapping audit to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms colour mapping report remains advisory (gameplay_verified and
        gameplay_taps_enabled false, results[].verified false), readiness
        remains diagnostic-only (game_taps_enabled and autonomous_play_ready
        false, diagnostic_ready true), occupancy provisional (verified=False),
        inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
        TypeError/ValueError on malformed inputs.
        """
        # 1. Colour mapping audit (advisory; never claims verification)
        report = audit(self.board_data, self.shooter_data, self.mapping_data)
        self.assertIsInstance(report, dict)
        self.assertEqual(len(report["results"]), 2)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertTrue(all(not item["verified"] for item in report["results"]))
        self.assertEqual(self.board_data, self.original_board)
        self.assertEqual(self.shooter_data, self.original_shooters)
        self.assertEqual(self.mapping_data, self.original_mappings)

        # 2. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "colour_mapping_advisory": True,
            "gameplay_verified": report["gameplay_verified"],
            "gameplay_taps_enabled": report["gameplay_taps_enabled"],
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_state_board)

        # 3. Occupancy mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            audit("not a dict", self.shooter_data, self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(self.board_data, "not a dict", self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(self.board_data, self.shooter_data, "not a dict")
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})  # bad state
        with self.assertRaises((TypeError, ValueError)):
            assess(self.state, None, {}, {}, {})  # bad audit
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])


if __name__ == "__main__":
    unittest.main()
