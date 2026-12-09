#!/usr/bin/env python3
"""Synthetic offline regressions for conveyor_timeline.build_timeline_report.

In-memory only. No private Level 39 fixtures. Taps remain disabled.
Does not claim identity verification or timestamps.
"""

import unittest

from conveyor_timeline import build_timeline_report, ORDER, WHITE_POSITIONS, BLUE_POSITIONS


def _minimal_observations():
    """Build a complete set of synthetic observations for all eight required positions."""
    observations = {}
    for i, side in enumerate(ORDER):
        white_id = WHITE_POSITIONS[i]
        blue_id = BLUE_POSITIONS[i]
        observations[white_id] = {
            "position_id": white_id,
            "ammo": 10 - i,
            "color": "white",
        }
        observations[blue_id] = {
            "position_id": blue_id,
            "ammo": 20 - i * 2,
            "color": "blue",
        }
    return observations


class ConveyorTimelineSyntheticTests(unittest.TestCase):
    def test_build_timeline_rejects_non_dict_observations(self):
        with self.assertRaises(TypeError):
            build_timeline_report(None)
        with self.assertRaises(TypeError):
            build_timeline_report([])
        with self.assertRaises(TypeError):
            build_timeline_report("not-a-dict")

    def test_build_timeline_rejects_non_string_keys(self):
        bad = {1: {"ammo": 5}, "bottom_1": {"ammo": 5}}
        with self.assertRaises(TypeError):
            build_timeline_report(bad)

    def test_build_timeline_rejects_empty_string_key(self):
        bad = {"": {"ammo": 5}}
        with self.assertRaises(TypeError):
            build_timeline_report(bad)

    def test_build_timeline_rejects_non_dict_item(self):
        bad = {"bottom_1": "not-a-dict"}
        with self.assertRaises(TypeError):
            build_timeline_report(bad)

    def test_build_timeline_rejects_missing_required_position(self):
        observations = _minimal_observations()
        del observations["bottom_1"]
        with self.assertRaises(ValueError) as cm:
            build_timeline_report(observations)
        self.assertIn("Missing observation", str(cm.exception))

    def test_build_timeline_rejects_negative_ammo(self):
        observations = _minimal_observations()
        observations["bottom_1"]["ammo"] = -1
        with self.assertRaises(ValueError) as cm:
            build_timeline_report(observations)
        self.assertIn("Invalid ammunition", str(cm.exception))

    def test_build_timeline_rejects_non_int_ammo(self):
        observations = _minimal_observations()
        observations["right_1"]["ammo"] = 5.5
        with self.assertRaises(ValueError):
            build_timeline_report(observations)

    def test_build_timeline_rejects_bool_ammo(self):
        observations = _minimal_observations()
        observations["top_1"]["ammo"] = True
        with self.assertRaises(ValueError):
            build_timeline_report(observations)

    def test_synthetic_positive_path_produces_advisory_report(self):
        observations = _minimal_observations()
        report = build_timeline_report(observations)

        self.assertIsInstance(report, dict)
        self.assertEqual(report["sequence"], ORDER)
        self.assertEqual(len(report["snapshots"]), 4)
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["timestamps_known"])
        # sequence_confirmed_by_user is hard-coded True in the current advisory path;
        # we do not treat it as verified evidence.
        self.assertTrue(report["sequence_confirmed_by_user"])

        white_ammo = report["candidate_tracks"]["white"]["ammo"]
        self.assertEqual(white_ammo, [10, 9, 8, 7])
        self.assertTrue(report["candidate_tracks"]["white"]["non_increasing"])

        blue_ammo = report["candidate_tracks"]["blue_cyan"]["ammo"]
        self.assertEqual(blue_ammo, [20, 18, 16, 14])
        self.assertTrue(report["candidate_tracks"]["blue_cyan"]["non_increasing"])

    def test_synthetic_report_contains_no_gameplay_verification(self):
        report = build_timeline_report(_minimal_observations())
        # Explicit safety assertions matching the module contract.
        self.assertFalse(report.get("gameplay_verified", False))
        self.assertFalse(report.get("actions_performed", False))
        self.assertFalse(report.get("game_taps_enabled", False))
        # Confirm the exact key used by the module.
        self.assertFalse(report["gameplay_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
