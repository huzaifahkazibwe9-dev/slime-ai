#!/usr/bin/env python3
"""Unit tests for persistent_transition.persistent_transition_report.

Non-breaking advisory report wrapper. Confirms safety flags, fail-closed
on TypeError/ValueError, and no mutation of inputs. Offline/advisory only.
"""

import copy
import unittest

from persistent_transition import persistent_transition_report


def _make_obs(grid_size=(2, 2), rgb=None):
    if rgb is None:
        rgb = [[[100, 100, 100] for _ in range(grid_size[1])] for _ in range(grid_size[0])]
    return {
        "image_size": [100, 100],
        "grid_size": list(grid_size),
        "bounds": [0, 0, 100, 100],
        "raw_rgb": rgb,
    }


class PersistentTransitionReportTests(unittest.TestCase):
    def setUp(self):
        self.base = _make_obs()
        self.first = _make_obs()
        self.second = _make_obs()

    def test_valid_no_change_report(self):
        report = persistent_transition_report(self.base, self.first, self.second)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["status"], "NO_PERSISTENT_CHANGE")
        self.assertEqual(report["result"]["persistent_changes"], 0)
        self.assertFalse(report["result"]["tile_removals_verified"])
        self.assertFalse(report["result"]["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_report(self):
        report = persistent_transition_report("not a dict", self.first, self.second)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a dict", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_value_error_incompatible_report(self):
        bad = _make_obs()
        bad["grid_size"] = [3, 3]
        report = persistent_transition_report(self.base, bad, self.second)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Incompatible", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_value_error_threshold_report(self):
        report = persistent_transition_report(self.base, self.first, self.second, threshold=-1)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-negative", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_no_mutation(self):
        base_copy = copy.deepcopy(self.base)
        first_copy = copy.deepcopy(self.first)
        second_copy = copy.deepcopy(self.second)
        persistent_transition_report(self.base, self.first, self.second)
        self.assertEqual(self.base, base_copy)
        self.assertEqual(self.first, first_copy)
        self.assertEqual(self.second, second_copy)

    def test_flags_always_present(self):
        for args in ((self.base, self.first, self.second), ("bad", self.first, self.second)):
            report = persistent_transition_report(*args)
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
