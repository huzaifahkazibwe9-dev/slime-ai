#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → stable_core_auditor.audit_pair → observation_region_audit.audit_observation.

Extends the longest pure in-memory advisory chain with pure region-graph audit on a synthetic screenshot observation after stable-core pair audit.
Confirms structural results only (region_count/colour_counts present; colour_truth_verified/shooter_mapping_verified/planning_authorized/gameplay_verified/game_taps_enabled remain False; inputs unchanged),
no mutation of inputs, fail-closed on malformed inputs (TypeError/ValueError), and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

import numpy as np

from stable_core_auditor import audit_pair, BOARD
from observation_region_audit import audit_observation
import main


def _make_synthetic_observation():
    board = [["red", "cyan"], ["red", "cyan"]]
    rgb = [[[255, 0, 0], [0, 255, 255]], [[255, 0, 0], [0, 255, 255]]]
    counts = {"red": 2, "cyan": 2}
    digest = "a" * 64
    return {
        "snapshot_id": "sha256:" + digest,
        "board_snapshot_id": "sha256:" + digest,
        "source_sha256": digest,
        "grid_size": [2, 2],
        "image_size": [200, 200],
        "bounds": [10, 10, 190, 190],
        "board": board,
        "raw_rgb": rgb,
        "counts": counts,
        "gameplay_verified": False,
        "vision_classification_verified": False,
        "game_taps_enabled": False,
    }


class TestLongestAdvisoryChainStableCoreObservationRegion(unittest.TestCase):
    def test_stable_core_then_observation_region_audit(self):
        # Prior: pure stable-core pair audit on synthetic image arrays
        min_h, min_w = BOARD[3], BOARD[2]
        img_a = np.zeros((min_h + 10, min_w + 10, 3), dtype=np.int16)
        img_b = img_a.copy()
        img_b[BOARD[1] + 50, BOARD[0] + 50] = [40, 0, 0]
        original_a = img_a.copy()
        original_b = img_b.copy()
        core_result = audit_pair(img_a, img_b)
        self.assertIsInstance(core_result, dict)
        self.assertIn("core_cells_checked", core_result)
        self.assertIn("core_changed_cells", core_result)
        self.assertNotIn("stable_core_verified", core_result)
        self.assertTrue(np.array_equal(img_a, original_a))
        self.assertTrue(np.array_equal(img_b, original_b))

        # New extension: pure observation region audit on independent synthetic data
        obs = _make_synthetic_observation()
        original_obs = copy.deepcopy(obs)
        region_result = audit_observation(obs)
        self.assertIsInstance(region_result, dict)
        self.assertIn("region_count", region_result)
        self.assertIn("colour_counts", region_result)
        self.assertIn("total_cells", region_result)
        self.assertFalse(region_result.get("colour_truth_verified", True))
        self.assertFalse(region_result.get("shooter_mapping_verified", True))
        self.assertFalse(region_result.get("planning_authorized", True))
        self.assertFalse(region_result.get("gameplay_verified", True))
        self.assertFalse(region_result.get("game_taps_enabled", True))
        # Source observation must not be mutated
        self.assertEqual(obs, original_obs)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_observation_region_fail_closed_on_malformed(self):
        good = _make_synthetic_observation()
        original = copy.deepcopy(good)
        with self.assertRaises(TypeError):
            audit_observation(None)
        with self.assertRaises(TypeError):
            audit_observation("not-a-dict")
        with self.assertRaises(TypeError):
            audit_observation([])
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(good)
            bad["gameplay_verified"] = True
            audit_observation(bad)
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(good)
            bad["counts"] = {"red": 99}
            audit_observation(bad)
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(good)
            bad["source_sha256"] = "b" * 64
            audit_observation(bad)
        # Input unchanged after failed calls
        self.assertEqual(good, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
