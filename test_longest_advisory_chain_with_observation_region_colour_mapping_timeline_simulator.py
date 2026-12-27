#!/usr/bin/env python3
"""Synthetic offline advisory-chain extension:
... → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_simulator.create_simulator.

Extends the longest pure in-memory advisory chain with pure conveyor simulator construction on synthetic shooter records after timeline construction.
Confirms structural results only (simulation_only/live_taps_enabled remain False; inputs unchanged),
no mutation of inputs, fail-closed on malformed inputs (TypeError), and GAME_TAPS_ENABLED remains False.

Offline/advisory only. No private fixtures or fabricated evidence.
"""

import copy
import unittest

from observation_region_audit import audit_observation
from colour_mapping_auditor import audit
from conveyor_timeline import build_timeline_report
from conveyor_simulator import create_simulator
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


class TestLongestAdvisoryChainObservationRegionColourMappingTimelineSimulator(unittest.TestCase):
    def test_observation_region_colour_mapping_timeline_simulator_extension(self):
        # Prior: pure observation region audit on synthetic data
        obs = _make_synthetic_observation()
        original_obs = copy.deepcopy(obs)
        region_result = audit_observation(obs)
        self.assertIsInstance(region_result, dict)
        self.assertIn("region_count", region_result)
        self.assertFalse(region_result.get("colour_truth_verified", True))
        self.assertFalse(region_result.get("gameplay_verified", True))
        self.assertEqual(obs, original_obs)

        # Prior: pure colour-mapping proximity audit
        board_data, shooter_data, mapping_data = _make_colour_mapping_inputs()
        original_board = copy.deepcopy(board_data)
        original_shooters = copy.deepcopy(shooter_data)
        original_mappings = copy.deepcopy(mapping_data)
        report = audit(board_data, shooter_data, mapping_data)
        self.assertIsInstance(report, dict)
        self.assertIn("method", report)
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertEqual(board_data, original_board)
        self.assertEqual(shooter_data, original_shooters)
        self.assertEqual(mapping_data, original_mappings)

        # Prior: pure conveyor timeline construction
        observations = {
            "bottom_1": {"ammo": 2, "colour": "white"},
            "right_2": {"ammo": 2, "colour": "white"},
            "top_2": {"ammo": 1, "colour": "white"},
            "left_1": {"ammo": 1, "colour": "white"},
            "bottom_2": {"ammo": 3, "colour": "blue"},
            "right_1": {"ammo": 2, "colour": "blue"},
            "top_1": {"ammo": 1, "colour": "blue"},
            "left_2": {"ammo": 0, "colour": "blue"},
        }
        original_observations = copy.deepcopy(observations)
        timeline_report = build_timeline_report(observations)
        self.assertIsInstance(timeline_report, dict)
        self.assertIn("sequence", timeline_report)
        self.assertFalse(timeline_report.get("identity_verified", True))
        self.assertFalse(timeline_report.get("gameplay_taps_enabled", True))
        self.assertEqual(observations, original_observations)

        # New extension: pure conveyor simulator construction on independent synthetic records
        shooter_records = [
            {"id": "synth-s1", "group_id": "pair", "ammo": 5},
            {"id": "synth-s2", "group_id": "pair", "ammo": 3},
        ]
        original_records = copy.deepcopy(shooter_records)
        sim = create_simulator(shooter_records)
        sim_report = sim.report()
        self.assertIsInstance(sim_report, dict)
        self.assertTrue(sim_report.get("simulation_only"))
        self.assertFalse(sim_report.get("live_actions_performed", True))
        self.assertFalse(sim_report.get("live_taps_enabled", True))
        self.assertFalse(sim_report.get("timing_calibrated_to_game", True))
        self.assertEqual(sim_report.get("tick_count"), 0)
        self.assertEqual(sim_report.get("conveyor_occupied"), 0)
        self.assertEqual(sim_report.get("active_shooters"), [])
        # Source inputs must not be mutated
        self.assertEqual(shooter_records, original_records)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_conveyor_simulator_fail_closed_on_malformed(self):
        records = [{"id": "s1", "ammo": 5}]
        original_records = copy.deepcopy(records)

        with self.assertRaises(TypeError):
            create_simulator(None)
        with self.assertRaises(TypeError):
            create_simulator("not-a-list")
        with self.assertRaises(TypeError):
            create_simulator([{"id": "s1", "ammo": 5}, "not-a-dict"])
        with self.assertRaises(TypeError):
            create_simulator(records, storage_occupied=-1)
        with self.assertRaises(TypeError):
            create_simulator(records, storage_occupied=True)
        with self.assertRaises(TypeError):
            create_simulator(records, config="not-config")

        # Inputs unchanged after failed calls
        self.assertEqual(records, original_records)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
