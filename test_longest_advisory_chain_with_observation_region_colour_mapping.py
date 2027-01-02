#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → observation_region_audit.audit_observation → colour_mapping_auditor.audit.

Extends the longest pure in-memory advisory chain with pure colour-mapping
proximity audit on synthetic board/shooter/mapping data after observation-region
audit. Confirms structural results only (method/results/board_colour_profiles
present; gameplay_verified/gameplay_taps_enabled remain False; per-result
verified remains False; inputs unchanged), no mutation of inputs, fail-closed
on malformed inputs (TypeError/ValueError), and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from observation_region_audit import audit_observation
from colour_mapping_auditor import audit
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


def _make_colour_mapping_inputs():
    """Minimal valid synthetic board, shooters and mappings for colour audit."""
    board_data = {
        "grid_size": [2, 2],
        "board": [
            ["red", "cyan"],
            ["red", "cyan"],
        ],
        "raw_rgb": [
            [[200, 20, 20], [20, 200, 200]],
            [[200, 20, 20], [20, 200, 200]],
        ],
    }
    shooter_data = {
        "visible_shooters": [
            {"id": "synth-s1", "color": {"name": "red", "rgb": [195, 25, 25]}},
            {"id": "synth-s2", "color": {"name": "cyan", "rgb": [25, 195, 195]}},
        ]
    }
    mapping_data = {
        "mappings": {
            "synth-s1": {"board_colour": "red", "status": "visual_candidate"},
            "synth-s2": {"board_colour": "cyan", "status": "visual_candidate"},
        }
    }
    return board_data, shooter_data, mapping_data


class TestLongestAdvisoryChainObservationRegionColourMapping(unittest.TestCase):
    def test_observation_region_then_colour_mapping_audit(self):
        # Prior: pure observation region audit on synthetic data
        obs = _make_synthetic_observation()
        original_obs = copy.deepcopy(obs)
        region_result = audit_observation(obs)
        self.assertIsInstance(region_result, dict)
        self.assertIn("region_count", region_result)
        self.assertIn("colour_counts", region_result)
        self.assertFalse(region_result.get("colour_truth_verified", True))
        self.assertFalse(region_result.get("gameplay_verified", True))
        self.assertFalse(region_result.get("game_taps_enabled", True))
        self.assertEqual(obs, original_obs)

        # New extension: pure colour-mapping proximity audit on independent data
        board_data, shooter_data, mapping_data = _make_colour_mapping_inputs()
        original_board = copy.deepcopy(board_data)
        original_shooters = copy.deepcopy(shooter_data)
        original_mappings = copy.deepcopy(mapping_data)
        report = audit(board_data, shooter_data, mapping_data)
        self.assertIsInstance(report, dict)
        self.assertIn("method", report)
        self.assertIn("results", report)
        self.assertIn("board_colour_profiles", report)
        self.assertIn("board_dimensions", report)
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("gameplay_taps_enabled", True))
        self.assertTrue(all(not item.get("verified", True) for item in report["results"]))
        self.assertIn("warning", report)
        # Source inputs must not be mutated
        self.assertEqual(board_data, original_board)
        self.assertEqual(shooter_data, original_shooters)
        self.assertEqual(mapping_data, original_mappings)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_colour_mapping_fail_closed_on_malformed(self):
        board_data, shooter_data, mapping_data = _make_colour_mapping_inputs()
        original_board = copy.deepcopy(board_data)
        original_shooters = copy.deepcopy(shooter_data)
        original_mappings = copy.deepcopy(mapping_data)

        with self.assertRaises(TypeError):
            audit(None, shooter_data, mapping_data)
        with self.assertRaises(TypeError):
            audit(board_data, None, mapping_data)
        with self.assertRaises(TypeError):
            audit(board_data, shooter_data, None)
        with self.assertRaises(TypeError):
            audit("not-a-dict", shooter_data, mapping_data)
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(board_data)
            del bad["board"]
            audit(bad, shooter_data, mapping_data)
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(board_data)
            del bad["grid_size"]
            audit(bad, shooter_data, mapping_data)
        with self.assertRaises(ValueError):
            bad = copy.deepcopy(shooter_data)
            del bad["visible_shooters"]
            audit(board_data, bad, mapping_data)
        with self.assertRaises(TypeError):
            bad = copy.deepcopy(mapping_data)
            bad["mappings"] = "not-a-dict"
            audit(board_data, shooter_data, bad)

        # Inputs unchanged after failed calls
        self.assertEqual(board_data, original_board)
        self.assertEqual(shooter_data, original_shooters)
        self.assertEqual(mapping_data, original_mappings)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
