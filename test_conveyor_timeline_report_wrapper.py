#!/usr/bin/env python3
"""Synthetic offline tests for conveyor_timeline.build_timeline_report_report.

Non-breaking advisory wrapper. Covers success path (contract preservation),
fail-closed TypeError/ValueError, explicit safety flags (all False),
and no mutation of inputs. Offline/advisory only.
"""

import unittest
import copy
import main

import conveyor_timeline


def _valid_observations(ammo_white=10, ammo_blue=8):
    obs = {}
    for pid in conveyor_timeline.WHITE_POSITIONS:
        obs[pid] = {"position_id": pid, "ammo": ammo_white, "colour": "white"}
    for pid in conveyor_timeline.BLUE_POSITIONS:
        obs[pid] = {"position_id": pid, "ammo": ammo_blue, "colour": "blue"}
    return obs


class TestConveyorTimelineReportWrapper(unittest.TestCase):
    def test_success_preserves_contract_and_flags(self):
        original = _valid_observations(ammo_white=12, ammo_blue=7)
        obs = copy.deepcopy(original)
        report = conveyor_timeline.build_timeline_report_report(obs)

        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["sequence"], ["bottom", "right", "top", "left"])
        self.assertEqual(len(report["result"]["snapshots"]), 4)
        self.assertEqual(report["result"]["candidate_tracks"]["white"]["ammo"], [12, 12, 12, 12])
        # Safety flags always False
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying report also keeps them False
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["live_execution_allowed"])
        # No mutation
        self.assertEqual(obs, original)

    def test_fail_closed_on_type_error(self):
        for bad in (None, [], "not-a-dict", 42):
            report = conveyor_timeline.build_timeline_report_report(bad)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIsInstance(report["error"], str)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_value_error_missing_position(self):
        obs = _valid_observations()
        del obs["bottom_1"]
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Missing observation", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_invalid_ammo(self):
        for bad_ammo in (None, "10", 1.5, True, -1):
            obs = _valid_observations()
            obs["right_1"]["ammo"] = bad_ammo
            report = conveyor_timeline.build_timeline_report_report(obs)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIsInstance(report["error"], str)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_fail_closed_on_non_dict_item(self):
        obs = _valid_observations()
        obs["top_2"] = "not-a-dict"
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a dict", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_zero_ammo_succeeds(self):
        obs = _valid_observations(ammo_white=0, ammo_blue=0)
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["candidate_tracks"]["white"]["ammo"], [0, 0, 0, 0])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_mutation_on_failure(self):
        original = _valid_observations()
        obs = copy.deepcopy(original)
        obs["left_1"] = None  # will fail
        report = conveyor_timeline.build_timeline_report_report(obs)
        self.assertFalse(report["ok"])
        # The dict itself is not mutated beyond the assignment we made
        self.assertIsNone(obs["left_1"])
        self.assertEqual(obs["bottom_1"], original["bottom_1"])

    def test_game_taps_remain_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)
        conveyor_timeline.build_timeline_report_report(_valid_observations())
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
