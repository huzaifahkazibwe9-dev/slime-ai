#!/usr/bin/env python3
"""Additional edge-case regressions for conveyor_timeline.build_timeline_report.

Covers TypeError on non-dict observations, non-string/empty position keys,
non-dict observation items; ValueError on missing required positions or
invalid ammunition (non-int, negative, bool). Confirms successful synthetic
path returns an advisory report with verification and gameplay flags false,
does not mutate inputs, and GAME_TAPS_ENABLED remains False.
"""

import unittest
import copy
import main

import conveyor_timeline


REQUIRED_POSITIONS = (
    conveyor_timeline.WHITE_POSITIONS + conveyor_timeline.BLUE_POSITIONS
)


def _valid_observations(ammo_white=10, ammo_blue=8):
    obs = {}
    for pid in conveyor_timeline.WHITE_POSITIONS:
        obs[pid] = {"position_id": pid, "ammo": ammo_white, "colour": "white"}
    for pid in conveyor_timeline.BLUE_POSITIONS:
        obs[pid] = {"position_id": pid, "ammo": ammo_blue, "colour": "blue"}
    return obs


class TestConveyorTimelineEdgeCases(unittest.TestCase):
    def test_observations_must_be_dict(self):
        with self.assertRaises(TypeError):
            conveyor_timeline.build_timeline_report(None)
        with self.assertRaises(TypeError):
            conveyor_timeline.build_timeline_report([])
        with self.assertRaises(TypeError):
            conveyor_timeline.build_timeline_report("not-a-dict")

    def test_keys_must_be_non_empty_strings(self):
        obs = _valid_observations()
        obs[""] = {"ammo": 1}
        with self.assertRaises(TypeError):
            conveyor_timeline.build_timeline_report(obs)
        obs = _valid_observations()
        obs[None] = {"ammo": 1}
        with self.assertRaises(TypeError):
            conveyor_timeline.build_timeline_report(obs)
        obs = _valid_observations()
        obs[123] = {"ammo": 1}
        with self.assertRaises(TypeError):
            conveyor_timeline.build_timeline_report(obs)

    def test_items_must_be_dicts(self):
        obs = _valid_observations()
        obs["bottom_1"] = "not-a-dict"
        with self.assertRaises(TypeError):
            conveyor_timeline.build_timeline_report(obs)
        obs = _valid_observations()
        obs["bottom_1"] = None
        with self.assertRaises(TypeError):
            conveyor_timeline.build_timeline_report(obs)

    def test_missing_required_positions(self):
        obs = _valid_observations()
        del obs["bottom_1"]
        with self.assertRaises(ValueError) as cm:
            conveyor_timeline.build_timeline_report(obs)
        self.assertIn("Missing observation", str(cm.exception))

    def test_invalid_ammo_types_and_values(self):
        for bad_ammo in (None, "10", 1.5, True, False, -1):
            obs = _valid_observations()
            obs["bottom_1"]["ammo"] = bad_ammo
            with self.assertRaises(ValueError):
                conveyor_timeline.build_timeline_report(obs)

    def test_successful_synthetic_report_is_advisory_and_pure(self):
        original = _valid_observations(ammo_white=12, ammo_blue=9)
        obs = copy.deepcopy(original)
        report = conveyor_timeline.build_timeline_report(obs)

        self.assertEqual(report["sequence"], ["bottom", "right", "top", "left"])
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["timestamps_known"])
        self.assertTrue(report["sequence_confirmed_by_user"])
        self.assertEqual(len(report["snapshots"]), 4)
        self.assertEqual(report["candidate_tracks"]["white"]["ammo"], [12, 12, 12, 12])
        self.assertEqual(report["candidate_tracks"]["blue_cyan"]["ammo"], [9, 9, 9, 9])
        # Pure: input unchanged
        self.assertEqual(obs, original)
        # Extra fields in observations are preserved
        self.assertEqual(obs["bottom_1"]["colour"], "white")

    def test_game_taps_remain_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)
        # Even after calling the function
        conveyor_timeline.build_timeline_report(_valid_observations())
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
