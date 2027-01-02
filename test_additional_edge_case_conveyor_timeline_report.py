#!/usr/bin/env python3
"""Additional synthetic offline edge-case tests for conveyor_timeline.build_timeline_report_report.

Extends coverage for empty observations, invalid keys/items, ammo boundaries,
decreasing sequences, extra keys, and consistent fail-closed safety flags.
Offline/advisory only. No private fixtures. Never enables gameplay taps.
"""

import unittest
import copy

import conveyor_timeline


def _valid_observations(ammo_white=10, ammo_blue=8):
    obs = {}
    for pid in conveyor_timeline.WHITE_POSITIONS:
        obs[pid] = {"position_id": pid, "ammo": ammo_white, "colour": "white"}
    for pid in conveyor_timeline.BLUE_POSITIONS:
        obs[pid] = {"position_id": pid, "ammo": ammo_blue, "colour": "blue"}
    return obs


class TestAdditionalConveyorTimelineReportEdges(unittest.TestCase):
    def _assert_safety(self, report):
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_dict_fails_missing(self):
        report = conveyor_timeline.build_timeline_report_report({})
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Missing observation", report["error"])
        self._assert_safety(report)

    def test_empty_string_key_type_error(self):
        obs = _valid_observations()
        obs[""] = {"ammo": 5}
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertFalse(report["ok"])
        self.assertIsInstance(report["error"], str)
        self._assert_safety(report)

    def test_whitespace_key_type_error(self):
        obs = _valid_observations()
        obs["   "] = {"ammo": 5}
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertFalse(report["ok"])
        self._assert_safety(report)

    def test_non_dict_item_type_error(self):
        obs = _valid_observations()
        obs["bottom_1"] = "not-a-dict"
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertFalse(report["ok"])
        self.assertIn("dict", report["error"].lower())
        self._assert_safety(report)

    def test_zero_ammo_success(self):
        obs = _valid_observations(ammo_white=0, ammo_blue=0)
        original = copy.deepcopy(obs)
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["candidate_tracks"]["white"]["ammo"], [0, 0, 0, 0])
        self.assertTrue(report["result"]["candidate_tracks"]["white"]["non_increasing"])
        self.assertEqual(obs, original)
        self._assert_safety(report)
        self.assertFalse(report["result"]["game_taps_enabled"])

    def test_decreasing_ammo_non_increasing_flag(self):
        obs = _valid_observations()
        # Make white ammo decreasing across the ORDER positions
        for i, pid in enumerate(conveyor_timeline.WHITE_POSITIONS):
            obs[pid]["ammo"] = 10 - i
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"]["candidate_tracks"]["white"]["non_increasing"])
        self.assertEqual(report["result"]["candidate_tracks"]["white"]["ammo"], [10, 9, 8, 7])
        self._assert_safety(report)

    def test_increasing_ammo_non_increasing_false(self):
        obs = _valid_observations()
        for i, pid in enumerate(conveyor_timeline.WHITE_POSITIONS):
            obs[pid]["ammo"] = i
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"]["candidate_tracks"]["white"]["non_increasing"])
        self._assert_safety(report)

    def test_extra_keys_ignored_success(self):
        obs = _valid_observations()
        obs["extra_position"] = {"ammo": 99, "colour": "red"}
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["result"]["snapshots"]), 4)
        self._assert_safety(report)

    def test_large_ammo_success_no_mutation(self):
        large = 10**9
        obs = _valid_observations(ammo_white=large, ammo_blue=large)
        original = copy.deepcopy(obs)
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["candidate_tracks"]["blue_cyan"]["ammo"], [large] * 4)
        self.assertEqual(obs, original)
        self._assert_safety(report)

    def test_negative_ammo_fails(self):
        obs = _valid_observations()
        obs["top_1"]["ammo"] = -5
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertFalse(report["ok"])
        self.assertIn("Invalid ammunition", report["error"])
        self._assert_safety(report)

    def test_bool_ammo_fails(self):
        obs = _valid_observations()
        obs["left_2"]["ammo"] = True  # bool is subclass of int but type() is not int
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertFalse(report["ok"])
        self._assert_safety(report)


if __name__ == "__main__":
    unittest.main()
