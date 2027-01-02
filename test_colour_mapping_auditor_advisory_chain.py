#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for colour_mapping_auditor.audit.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from colour_mapping_auditor import audit
from occupancy_mask import build_occupancy_mask
import main


def make_valid_inputs():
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


class ColourMappingAuditorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board_data, self.shooter_data, self.mapping_data = make_valid_inputs()
        self.original_board = copy.deepcopy(self.board_data)
        self.original_shooters = copy.deepcopy(self.shooter_data)
        self.original_mappings = copy.deepcopy(self.mapping_data)
        # Independent board for occupancy
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_colour_mapping_auditor_advisory_chain(self):
        """Extend synthetic offline pipeline with colour_mapping_auditor.audit
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (gameplay_verified and gameplay_taps_enabled
        remain False, results[].verified False), inputs not mutated, occupancy
        provisional, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        report = audit(self.board_data, self.shooter_data, self.mapping_data)
        self.assertIsInstance(report, dict)
        self.assertEqual(len(report["results"]), 2)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(all(not item["verified"] for item in report["results"]))
        self.assertIn("warning", report)

        # Inputs are never mutated
        self.assertEqual(self.board_data, self.original_board)
        self.assertEqual(self.shooter_data, self.original_shooters)
        self.assertEqual(self.mapping_data, self.original_mappings)

        # Chain to occupancy_mask on an independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed cases
        with self.assertRaises((TypeError, ValueError)):
            audit("not a dict", self.shooter_data, self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(self.board_data, "not a dict", self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            audit(self.board_data, self.shooter_data, "not a dict")
        with self.assertRaises((TypeError, ValueError, KeyError)):
            bad_board = copy.deepcopy(self.board_data)
            bad_board["board"] = "not a list"
            audit(bad_board, self.shooter_data, self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            bad_board = copy.deepcopy(self.board_data)
            bad_board["raw_rgb"][0][0] = [255, 255]  # short RGB
            audit(bad_board, self.shooter_data, self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            bad_shooters = copy.deepcopy(self.shooter_data)
            bad_shooters["visible_shooters"][0]["color"]["rgb"] = [240, 240, "bad"]
            audit(self.board_data, bad_shooters, self.mapping_data)
        with self.assertRaises((TypeError, ValueError)):
            bad_board = copy.deepcopy(self.board_data)
            bad_board["board"][0][0] = ""  # empty label
            audit(bad_board, self.shooter_data, self.mapping_data)

        # Safety
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(audit, "game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
