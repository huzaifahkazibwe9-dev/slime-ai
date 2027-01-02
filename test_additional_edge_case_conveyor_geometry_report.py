#!/usr/bin/env python3
"""Additional synthetic offline edge-case tests for conveyor_geometry.calculate_firing_geometry_report.

Extends coverage for all valid segments, non-mutation of inputs, large/zero/negative
dimensions, None/bool/nonfinite/empty sequences, and consistent fail-closed safety flags.
Offline/advisory only. No private fixtures. Never enables gameplay taps.
"""

import unittest
import copy
from math import nan, inf

from conveyor_geometry import calculate_firing_geometry_report


class TestAdditionalConveyorGeometryReportEdges(unittest.TestCase):
    def setUp(self):
        self.valid_center = (540, 1800)
        self.image_size = (1080, 2220)
        self.board_bounds = (201, 431, 881, 1113)
        self.grid_size = (35, 35)

    def _assert_safety(self, report):
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_all_valid_segments_success(self):
        for segment in ("bottom", "top", "left", "right"):
            original_center = copy.deepcopy(self.valid_center)
            report = calculate_firing_geometry_report(
                self.valid_center, segment, self.image_size,
                board_bounds=self.board_bounds, grid_size=self.grid_size,
                position_verified=True,
            )
            self.assertTrue(report["ok"], msg=segment)
            self.assertIsNone(report["error"])
            self.assertIsInstance(report["result"], dict)
            self.assertEqual(report["result"]["segment"], segment)
            self.assertIn(report["result"]["direction"], ("up", "down", "left", "right"))
            self.assertTrue(report["result"]["verified_screen_position"])
            self.assertFalse(report["result"]["game_taps_enabled"])
            self._assert_safety(report)
            self.assertEqual(self.valid_center, original_center)

    def test_none_and_empty_inputs_fail_closed(self):
        for bad_center in (None, (), [], (540,), (540, 1800, 1)):
            report = calculate_firing_geometry_report(bad_center, "bottom", self.image_size)
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("length-2", report["error"].lower())
            self._assert_safety(report)

        report = calculate_firing_geometry_report(self.valid_center, None, self.image_size)
        self.assertFalse(report["ok"])
        self.assertIn("string", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report(self.valid_center, "bottom", None)
        self.assertFalse(report["ok"])
        self.assertIn("length-2", report["error"].lower())
        self._assert_safety(report)

    def test_bool_and_nonfinite_fail_closed(self):
        report = calculate_firing_geometry_report((True, 1800), "bottom", self.image_size)
        self.assertFalse(report["ok"])
        self.assertIn("number", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report((540, nan), "bottom", self.image_size)
        self.assertFalse(report["ok"])
        self.assertIn("number", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report(self.valid_center, "bottom", (inf, 2220))
        self.assertFalse(report["ok"])
        self.assertIn("number", report["error"].lower())
        self._assert_safety(report)

    def test_zero_and_negative_dimensions_fail_closed(self):
        report = calculate_firing_geometry_report(self.valid_center, "bottom", (0, 2220))
        self.assertFalse(report["ok"])
        self.assertIn("invalid", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report(self.valid_center, "bottom", (1080, -10))
        self.assertFalse(report["ok"])
        self.assertIn("invalid", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report(
            self.valid_center, "bottom", self.image_size, grid_size=(0, 35)
        )
        self.assertFalse(report["ok"])
        self.assertIn("invalid", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report(
            self.valid_center, "bottom", self.image_size, grid_size=(35, -1)
        )
        self.assertFalse(report["ok"])
        self.assertIn("invalid", report["error"].lower())
        self._assert_safety(report)

    def test_large_synthetic_success_no_mutation(self):
        large_center = (5000, 8000)
        large_size = (10000, 15000)
        original_center = copy.deepcopy(large_center)
        original_size = copy.deepcopy(large_size)
        report = calculate_firing_geometry_report(
            large_center, "left", large_size, position_verified=False
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["direction"], "right")
        self.assertFalse(report["result"]["verified_screen_position"])
        self._assert_safety(report)
        self.assertEqual(large_center, original_center)
        self.assertEqual(large_size, original_size)

    def test_unknown_segment_and_whitespace_fail_closed(self):
        report = calculate_firing_geometry_report(self.valid_center, "diagonal", self.image_size)
        self.assertFalse(report["ok"])
        self.assertIn("unknown", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report(self.valid_center, "   ", self.image_size)
        self.assertFalse(report["ok"])
        self.assertIn("unknown", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report(self.valid_center, "Bottom", self.image_size)
        # lower() so should succeed
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["segment"], "bottom")
        self._assert_safety(report)

    def test_bad_board_bounds_fail_closed(self):
        report = calculate_firing_geometry_report(
            self.valid_center, "bottom", self.image_size, board_bounds=(1, 2, 3)
        )
        self.assertFalse(report["ok"])
        self.assertIn("length-4", report["error"].lower())
        self._assert_safety(report)

        report = calculate_firing_geometry_report(
            self.valid_center, "bottom", self.image_size, board_bounds=(True, 2, 3, 4)
        )
        self.assertFalse(report["ok"])
        self.assertIn("number", report["error"].lower())
        self._assert_safety(report)


if __name__ == "__main__":
    unittest.main()
