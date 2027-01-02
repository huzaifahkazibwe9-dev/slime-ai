#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for observation_region_audit.audit_observation.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from observation_region_audit import audit_observation
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_observation(width=3, height=2):
    """Minimal valid observation dict with matching board / raw_rgb / counts."""
    board = [
        ["cyan", "cyan", "white"],
        ["cyan", "white", "white"],
    ][:height]
    board = [row[:width] for row in board]
    raw_rgb = [
        [[10, 180, 230], [10, 180, 230], [245, 245, 245]],
        [[10, 180, 230], [245, 245, 245], [245, 245, 245]],
    ][:height]
    raw_rgb = [row[:width] for row in raw_rgb]
    from collections import Counter
    counts = dict(Counter(c for row in board for c in row))
    return {
        "image_size": [300, 200],
        "grid_size": [width, height],
        "bounds": [10, 10, 290, 190],
        "board": board,
        "raw_rgb": raw_rgb,
        "counts": counts,
        "source_sha256": "c" * 64,
        "snapshot_id": "sha256:" + "c" * 64,
        "board_snapshot_id": "sha256:" + "c" * 64,
        "gameplay_verified": False,
        "vision_classification_verified": False,
        "game_taps_enabled": False,
    }


class ObservationRegionAuditAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.data = _make_synthetic_observation()
        self.original_board = copy.deepcopy(self.data["board"])
        self.original_counts = copy.deepcopy(self.data["counts"])

    def test_synthetic_observation_region_audit_advisory_chain(self):
        """Extend synthetic offline pipeline with observation_region_audit.audit_observation
        chained to occupancy_mask on pure in-memory synthetic screenshot observation.
        Confirms advisory region report with colour_truth_verified, shooter_mapping_verified,
        planning_authorized, gameplay_verified and game_taps_enabled remaining false,
        inputs not mutated, occupancy provisional (verified=False), and fail-closed
        TypeError/ValueError on invalid data. No private fixtures. Offline/advisory only.
        """
        report = audit_observation(self.data)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["total_cells"], 6)
        self.assertEqual(report["region_count"], 2)
        self.assertFalse(report["colour_truth_verified"])
        self.assertFalse(report["shooter_mapping_verified"])
        self.assertFalse(report["planning_authorized"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(all(report["integrity_checks"].values()))
        self.assertIn("Regions are derived from provisional", report["interpretation"])

        # Chain board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.data["board"])
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 3)
        self.assertEqual(occupancy["height"], 2)
        # cyan is background, white is foreground
        self.assertGreater(occupancy["foreground_total"], 0)

        # Inputs are never mutated
        self.assertEqual(self.data["board"], self.original_board)
        self.assertEqual(self.data["counts"], self.original_counts)

        # Fail-closed checks
        with self.assertRaises(TypeError):
            audit_observation(None)
        with self.assertRaises(TypeError):
            audit_observation([])
        with self.assertRaises(TypeError):
            audit_observation("not a dict")
        with self.assertRaises(TypeError):
            audit_observation(42)

        bad = copy.deepcopy(self.data)
        bad["grid_size"] = [3]
        with self.assertRaises(TypeError):
            audit_observation(bad)

        bad = copy.deepcopy(self.data)
        bad["board"] = [["cyan", "cyan"]]
        with self.assertRaises(ValueError):
            audit_observation(bad)

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))


if __name__ == "__main__":
    unittest.main()
