#!/usr/bin/env python3
"""Additional edge-case regressions for conveyor_consistency_auditor.build_consistency_report.

Covers TypeError on non-dict timeline/original, non-string/empty position keys,
non-dict observations, non-list snapshots; confirms bool/negative ammo are treated
as invalid (error, not crash); valid synthetic call remains advisory
(gameplay_taps_enabled=False, identity_verified=False); inputs not mutated;
GAME_TAPS_ENABLED remains False.
"""

import unittest
import copy

import conveyor_consistency_auditor


class TestConveyorConsistencyAuditorEdgeCases(unittest.TestCase):
    def test_timeline_and_original_must_be_dicts(self):
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report(None, {})
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report([], {})
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report({}, None)
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report({}, [])

    def test_original_keys_must_be_nonempty_strings(self):
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report(
                {"sequence": [], "snapshots": []},
                {"": {"position_id": ""}},
            )
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report(
                {"sequence": [], "snapshots": []},
                {123: {"position_id": "x"}},
            )

    def test_original_values_must_be_dicts(self):
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report(
                {"sequence": [], "snapshots": []},
                {"bottom_1": "not-a-dict"},
            )
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report(
                {"sequence": [], "snapshots": []},
                {"bottom_1": None},
            )

    def test_snapshots_must_be_list(self):
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report(
                {"sequence": ["bottom", "right", "top", "left"], "snapshots": "not-list"},
                {},
            )
        with self.assertRaises(TypeError):
            conveyor_consistency_auditor.build_consistency_report(
                {"sequence": ["bottom", "right", "top", "left"], "snapshots": None},
                {},
            )

    def test_bool_and_negative_ammo_are_invalid_but_do_not_raise(self):
        # Minimal structure so we reach the ammo check; errors collected, no exception
        timeline = {
            "sequence": ["bottom", "right", "top", "left"],
            "snapshots": [
                {
                    "side": "bottom",
                    "white_candidate": {"position_id": "bottom_1", "ammo": True},
                    "blue_cyan_candidate": {"position_id": "bottom_2", "ammo": -1},
                },
                {"side": "right", "white_candidate": {}, "blue_cyan_candidate": {}},
                {"side": "top", "white_candidate": {}, "blue_cyan_candidate": {}},
                {"side": "left", "white_candidate": {}, "blue_cyan_candidate": {}},
            ],
        }
        original = {
            "bottom_1": {"position_id": "bottom_1", "ammo": True},
            "bottom_2": {"position_id": "bottom_2", "ammo": -1},
        }
        report = conveyor_consistency_auditor.build_consistency_report(timeline, original)
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["identity_verified"])
        self.assertTrue(any("invalid ammunition" in e for e in report["errors"]))
        self.assertEqual(report["overall_status"], "INCONSISTENCIES_FOUND")

    def test_valid_synthetic_is_advisory_and_does_not_mutate(self):
        timeline = {
            "sequence": ["bottom", "right", "top", "left"],
            "snapshots": [
                {
                    "side": "bottom",
                    "white_candidate": {"position_id": "bottom_1", "ammo": 5},
                    "blue_cyan_candidate": {"position_id": "bottom_2", "ammo": 4},
                },
                {
                    "side": "right",
                    "white_candidate": {"position_id": "right_2", "ammo": 4},
                    "blue_cyan_candidate": {"position_id": "right_1", "ammo": 3},
                },
                {
                    "side": "top",
                    "white_candidate": {"position_id": "top_2", "ammo": 3},
                    "blue_cyan_candidate": {"position_id": "top_1", "ammo": 2},
                },
                {
                    "side": "left",
                    "white_candidate": {"position_id": "left_1", "ammo": 2},
                    "blue_cyan_candidate": {"position_id": "left_2", "ammo": 1},
                },
            ],
        }
        original = {
            "bottom_1": {"position_id": "bottom_1", "ammo": 5},
            "bottom_2": {"position_id": "bottom_2", "ammo": 4},
            "right_2": {"position_id": "right_2", "ammo": 4},
            "right_1": {"position_id": "right_1", "ammo": 3},
            "top_2": {"position_id": "top_2", "ammo": 3},
            "top_1": {"position_id": "top_1", "ammo": 2},
            "left_1": {"position_id": "left_1", "ammo": 2},
            "left_2": {"position_id": "left_2", "ammo": 1},
        }
        tl_copy = copy.deepcopy(timeline)
        orig_copy = copy.deepcopy(original)
        report = conveyor_consistency_auditor.build_consistency_report(timeline, original)
        self.assertEqual(report["overall_status"], "CONSISTENT_CANDIDATE_DATA")
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["identity_verified"])
        self.assertEqual(timeline, tl_copy)
        self.assertEqual(original, orig_copy)
        self.assertIn("limitations", report)

    def test_game_taps_remain_disabled(self):
        self.assertFalse(getattr(conveyor_consistency_auditor, "GAME_TAPS_ENABLED", False))
        report = conveyor_consistency_auditor.build_consistency_report(
            {"sequence": [], "snapshots": []},
            {},
        )
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
