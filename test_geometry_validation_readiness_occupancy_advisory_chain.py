#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining geometry_validation.validate_calibration
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms geometry validation remains advisory (actual_firing_verified and
gameplay_access_enabled remain false), readiness assessment stays diagnostic-only
(game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on
valid 35x35 state), occupancy provisional (verified=False), inputs not mutated,
GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on
malformed inputs.
Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from geometry_validation import validate_calibration
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _minimal_valid_calibration():
    """Minimal synthetic calibration that passes all checks against EXPECTED."""
    return {
        "verified_by_user": True,
        "image_size": [1080, 2220],
        "board_grid": [35, 35],
        "directions": {
            "bottom": "up",
            "right": "left",
            "top": "down",
            "left": "right",
        },
        "shooters": [
            {"id": "bottom_1", "segment": "bottom", "center": [400, 1500]},
            {"id": "bottom_2", "segment": "bottom", "center": [535, 1500]},
            {"id": "right_1", "segment": "right", "center": [1000, 665]},
            {"id": "right_2", "segment": "right", "center": [1000, 805]},
            {"id": "top_1", "segment": "top", "center": [730, 300]},
            {"id": "top_2", "segment": "top", "center": [845, 300]},
            {"id": "left_1", "segment": "left", "center": [100, 470]},
            {"id": "left_2", "segment": "left", "center": [100, 610]},
        ],
    }


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-geo-1", color="red", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class GeometryValidationReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.calibration = _minimal_valid_calibration()
        self.original_calibration = copy.deepcopy(self.calibration)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_geometry_validation_readiness_occupancy_advisory_chain(self):
        """Chain validate_calibration -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and GAME_TAPS_ENABLED remains False.
        """
        # 1. Geometry validation on synthetic calibration (advisory only)
        report = validate_calibration(self.calibration)
        self.assertIsInstance(report, dict)
        self.assertTrue(report.get("all_coordinate_checks_passed"))
        self.assertFalse(report.get("actual_firing_verified", True))
        self.assertFalse(report.get("gameplay_access_enabled", True))
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertEqual(report.get("shooters_checked"), 8)

        # Inputs not mutated
        self.assertEqual(self.calibration, self.original_calibration)

        # 2. Derive incomplete advisory dict and chain to readiness
        firing = {
            "actual_firing_verified": report.get("actual_firing_verified"),
            "gameplay_access_enabled": report.get("gameplay_access_enabled"),
            "all_coordinate_checks_passed": report.get("all_coordinate_checks_passed"),
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration_dict = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration_dict, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # With 35x35 and valid state, diagnostic_ready can be true while still not play-ready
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
        self.assertEqual(self.calibration, self.original_calibration)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration(None)
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration({})
        with self.assertRaises((TypeError, ValueError)):
            validate_calibration({"verified_by_user": False})
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
