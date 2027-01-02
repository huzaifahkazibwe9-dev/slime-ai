#!/usr/bin/env python3
"""Synthetic offline multi-module advisory chain: conveyor identity validation
to consistency audit to firing geometry.

Chains conveyor_identity_matcher validators to conveyor_consistency_auditor.build_consistency_report
and then to conveyor_geometry.calculate_firing_geometry on pure in-memory synthetic data.
Confirms all outputs remain advisory/structural, inputs not mutated, occupancy
provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed
TypeError/ValueError on malformed inputs.

No private fixtures. Offline/advisory only. No gameplay taps.
"""

import copy
import unittest

from conveyor_identity_matcher import (
    validate_visual_observations,
    validate_visual_provenance,
    validate_observation_provenance,
)
from conveyor_consistency_auditor import build_consistency_report
from conveyor_geometry import calculate_firing_geometry
from occupancy_mask import build_occupancy_mask
import main


EXPECTED_POSITIONS = [
    "bottom_1", "bottom_2", "right_1", "right_2",
    "top_1", "top_2", "left_1", "left_2",
]


def make_valid_observations():
    return [
        {"position_id": pos, "colour": "white" if "1" in pos else "blue", "ammo": 10}
        for pos in EXPECTED_POSITIONS
    ]


def make_valid_visual():
    return {
        "board_snapshot_id": "sha256:" + "b" * 64,
        "capture_session_id": "synthetic-session-001",
        "captured_at": "2026-12-16T05:00:00+03:00",
        "timestamp_identified": True,
    }


def make_valid_timeline_and_original():
    original = {
        "bottom_1": {"position_id": "bottom_1", "ammo": 10, "colour": "white"},
        "right_2": {"position_id": "right_2", "ammo": 8, "colour": "white"},
        "top_2": {"position_id": "top_2", "ammo": 5, "colour": "white"},
        "left_1": {"position_id": "left_1", "ammo": 5, "colour": "white"},
        "bottom_2": {"position_id": "bottom_2", "ammo": 12, "colour": "blue"},
        "right_1": {"position_id": "right_1", "ammo": 9, "colour": "blue"},
        "top_1": {"position_id": "top_1", "ammo": 4, "colour": "blue"},
        "left_2": {"position_id": "left_2", "ammo": 0, "colour": "blue"},
    }
    snapshots = [
        {
            "side": side,
            "white_candidate": copy.deepcopy(original[f"{side}_1" if side != "right" else "right_2"]),
            "blue_cyan_candidate": copy.deepcopy(original[f"{side}_2" if side != "right" else "right_1"]),
        }
        for side in ["bottom", "right", "top", "left"]
    ]
    # Fix the mapping to match the expected keys used in the existing test
    snapshots = [
        {
            "side": "bottom",
            "white_candidate": copy.deepcopy(original["bottom_1"]),
            "blue_cyan_candidate": copy.deepcopy(original["bottom_2"]),
        },
        {
            "side": "right",
            "white_candidate": copy.deepcopy(original["right_2"]),
            "blue_cyan_candidate": copy.deepcopy(original["right_1"]),
        },
        {
            "side": "top",
            "white_candidate": copy.deepcopy(original["top_2"]),
            "blue_cyan_candidate": copy.deepcopy(original["top_1"]),
        },
        {
            "side": "left",
            "white_candidate": copy.deepcopy(original["left_1"]),
            "blue_cyan_candidate": copy.deepcopy(original["left_2"]),
        },
    ]
    timeline = {
        "sequence": ["bottom", "right", "top", "left"],
        "snapshots": snapshots,
        "sequence_confirmed_by_user": False,
        "timestamps_known": False,
    }
    return timeline, original


class ConveyorIdentityConsistencyGeometryAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.observations = make_valid_observations()
        self.original_observations = copy.deepcopy(self.observations)
        self.visual = make_valid_visual()
        self.original_visual = copy.deepcopy(self.visual)
        self.timeline, self.original = make_valid_timeline_and_original()
        self.original_timeline = copy.deepcopy(self.timeline)
        self.original_observations_dict = copy.deepcopy(self.original)
        self.occupancy_board = [["cyan", None, "cyan"], [None, "white", None]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.screen_center = (200, 400)
        self.image_size = (400, 800)
        self.board_bounds = (50, 100, 350, 700)
        self.grid_size = (5, 5)
        self.original_center = copy.deepcopy(self.screen_center)
        self.original_size = copy.deepcopy(self.image_size)
        self.original_bounds = copy.deepcopy(self.board_bounds)
        self.original_grid = copy.deepcopy(self.grid_size)

    def test_identity_consistency_geometry_advisory_chain(self):
        """Chain identity validation to consistency report to firing geometry.

        Confirms all remain advisory, safety flags stay false, source inputs
        not mutated, and geometry reports a structural first cell without
        claiming live-game verification.
        """
        # Identity validators
        errors = validate_visual_observations(self.observations, EXPECTED_POSITIONS)
        self.assertEqual(errors, [])
        provenance_errors = validate_visual_provenance(self.visual)
        self.assertEqual(provenance_errors, [])
        obs_errors = validate_observation_provenance(self.observations, self.visual)
        self.assertEqual(obs_errors, [])

        # Consistency auditor
        report = build_consistency_report(self.timeline, self.original)
        self.assertIsInstance(report, dict)
        self.assertEqual(report.get("report_type"), "conveyor_consistency_audit")
        self.assertFalse(report.get("identity_verified", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))

        # Geometry (independent synthetic)
        geometry = calculate_firing_geometry(
            screen_center=self.screen_center,
            segment="bottom",
            image_size=self.image_size,
            board_bounds=self.board_bounds,
            grid_size=self.grid_size,
            position_verified=False,
        )
        self.assertIsInstance(geometry, dict)
        self.assertFalse(geometry.get("game_taps_enabled", True))
        self.assertFalse(geometry.get("verified_screen_position", True))
        self.assertIn(geometry["direction"], ("up", "down", "left", "right"))
        self.assertIsInstance(geometry["first_board_cell"], (tuple, list))

        # Occupancy provisional
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Inputs not mutated
        self.assertEqual(self.observations, self.original_observations)
        self.assertEqual(self.visual, self.original_visual)
        self.assertEqual(self.timeline, self.original_timeline)
        self.assertEqual(self.original, self.original_observations_dict)
        self.assertEqual(self.occupancy_board, self.original_occupancy)
        self.assertEqual(self.screen_center, self.original_center)
        self.assertEqual(self.image_size, self.original_size)
        self.assertEqual(self.board_bounds, self.original_bounds)
        self.assertEqual(self.grid_size, self.original_grid)

        # Safety invariant
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))

    def test_fail_closed_on_malformed_identity_and_consistency(self):
        """Fail-closed TypeError/ValueError on malformed inputs before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_observations(None, EXPECTED_POSITIONS)
        with self.assertRaises((TypeError, ValueError)):
            validate_visual_provenance(None)
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report(None, self.original)
        with self.assertRaises((TypeError, ValueError)):
            build_consistency_report(self.timeline, None)
        with self.assertRaises((TypeError, ValueError)):
            calculate_firing_geometry(
                screen_center=None,
                segment="bottom",
                image_size=self.image_size,
                board_bounds=self.board_bounds,
                grid_size=self.grid_size,
            )
        # Confirm still no mutation after failures
        self.assertEqual(self.observations, self.original_observations)
        self.assertEqual(self.timeline, self.original_timeline)
        self.assertFalse(getattr(main, "GAME_TAPS_ENABLED", True))


if __name__ == "__main__":
    unittest.main()
