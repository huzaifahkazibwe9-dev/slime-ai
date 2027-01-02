#!/usr/bin/env python3
"""Synthetic multi-module offline advisory pipeline regression.

Chains pure in-memory functions from ammo_reconciliation, colour_mapping_auditor,
and occupancy_mask on small synthetic boards and observations.
Confirms all outputs remain provisional/advisory, inputs are not mutated,
GAME_TAPS_ENABLED stays False, and fail-closed TypeError/ValueError on malformed inputs.
No private fixtures. Offline/advisory only.
"""

import copy
import unittest

from ammo_reconciliation import (
    reconcile_simulated_ammo,
    validate_ammo_observation,
)
from colour_mapping_auditor import audit as audit_colour_mapping
from occupancy_mask import build_occupancy_mask
import main


class MultiModuleAmmoColourOccupancyAdvisoryPipelineTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            ["blue", None, "green"],
            [None, "yellow", "yellow"],
        ]
        self.original_board = copy.deepcopy(self.board)

        self.observations = {
            "position_id": "bottom_1",
            "capture_session_id": "synthetic-offline-not-a-game-capture",
            "board_snapshot_id": "synthetic-board-1",
            "observed_at": "2026-12-16T00:00:00+03:00",
            "ammo_verified_by_user": True,
        }
        self.original_observations = copy.deepcopy(self.observations)

        # Minimal synthetic colour-mapping inputs (no filesystem)
        self.board_data = {
            "board": [["red", "blue"], [None, "green"]],
            "raw_rgb": [[[200, 0, 0], [0, 0, 200]], [[0, 0, 0], [0, 200, 0]]],
            "grid_size": [2, 2],
        }
        self.shooter_data = {
            "visible_shooters": [
                {
                    "id": "s1",
                    "color": {"name": "red", "rgb": [210, 10, 10]},
                }
            ]
        }
        self.mapping_data = {
            "mappings": {
                "s1": {"board_colour": "red", "status": "candidate"}
            }
        }
        self.original_board_data = copy.deepcopy(self.board_data)
        self.original_shooter_data = copy.deepcopy(self.shooter_data)
        self.original_mapping_data = copy.deepcopy(self.mapping_data)

    def test_synthetic_ammo_colour_occupancy_advisory_pipeline(self):
        """Chain ammo validation/reconciliation, colour mapping audit, and occupancy
        on pure synthetic data. All results must stay advisory/provisional.
        """
        # Ammo observation validation (advisory; verified only with explicit confirmation)
        evidence = validate_ammo_observation("bottom_1", 12, self.observations)
        self.assertIsInstance(evidence, dict)
        self.assertTrue(evidence["verified"])  # only because of explicit confirmation flag
        self.assertTrue(evidence["checks"]["explicit_user_confirmation"])
        self.assertEqual(evidence["ammo"], 12)
        self.assertFalse(evidence.get("gameplay_verified", False))

        # Ammo reconciliation (advisory conservation check)
        recon = reconcile_simulated_ammo(12, 3, 9)
        self.assertTrue(recon["consistent"])
        self.assertEqual(recon["status"], "RECONCILED")
        self.assertEqual(recon["expected_remaining"], 9)
        self.assertFalse(recon.get("gameplay_verified", False))

        # Colour mapping audit (always advisory; verified remains False)
        mapping_report = audit_colour_mapping(
            self.board_data, self.shooter_data, self.mapping_data
        )
        self.assertIsInstance(mapping_report, dict)
        self.assertFalse(mapping_report["gameplay_verified"])
        self.assertFalse(mapping_report["gameplay_taps_enabled"])
        self.assertIn("warning", mapping_report)
        self.assertGreater(len(mapping_report["results"]), 0)
        for result in mapping_report["results"]:
            self.assertFalse(result["verified"])

        # Occupancy mask is always provisional
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy.get("height"), 3)
        self.assertEqual(occupancy.get("width"), 3)

        # No inputs mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.observations, self.original_observations)
        self.assertEqual(self.board_data, self.original_board_data)
        self.assertEqual(self.shooter_data, self.original_shooter_data)
        self.assertEqual(self.mapping_data, self.original_mapping_data)

        # Global safety flag remains false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Each module rejects malformed inputs with TypeError/ValueError
        before producing any advisory result.
        """
        # Ammo validation rejects bad types; negative ammo is advisory (verified=False), not raised
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation(None, 12, self.observations)
        with self.assertRaises((TypeError, ValueError)):
            validate_ammo_observation("bottom_1", 12, "not-a-dict")
        # Negative ammo yields unverified evidence rather than exception
        neg_evidence = validate_ammo_observation("bottom_1", -1, self.observations)
        self.assertFalse(neg_evidence["verified"])
        self.assertFalse(neg_evidence["checks"]["ammo_is_non_negative_integer"])

        # Reconciliation rejects non-integer counts
        bad_recon = reconcile_simulated_ammo("12", 3, 9)
        self.assertFalse(bad_recon["consistent"])
        self.assertEqual(bad_recon["status"], "INVALID_AMMUNITION_COUNTS")

        # Colour mapping rejects non-dicts
        with self.assertRaises(TypeError):
            audit_colour_mapping(None, self.shooter_data, self.mapping_data)
        with self.assertRaises(TypeError):
            audit_colour_mapping(self.board_data, None, self.mapping_data)
        with self.assertRaises(TypeError):
            audit_colour_mapping(self.board_data, self.shooter_data, None)

        # Occupancy rejects malformed boards
        bad_boards = [None, "not-a-board", [["red", 1]], [["red", ""]]]
        for bad in bad_boards:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises((TypeError, ValueError)):
                    build_occupancy_mask(bad)

        # Safety still holds
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
