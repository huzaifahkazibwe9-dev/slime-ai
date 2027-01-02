#!/usr/bin/env python3
"""Additional synthetic offline edge-case tests for geometry_adapter.apply_geometry_report.

Extends coverage for all valid segments, non-mutation of inputs on failure paths,
large/zero/negative dimensions, None/bool/nonfinite/empty sequences, case-insensitive
segments, and consistent fail-closed safety flags.
Offline/advisory only. No private fixtures. Never enables gameplay taps.
"""

import unittest
import copy
from math import nan, inf

from game_state import Shooter
from geometry_adapter import apply_geometry_report


class TestAdditionalGeometryAdapterReportEdges(unittest.TestCase):
    def setUp(self):
        self.valid_center = (540, 1800)
        self.image_size = (1080, 2220)
        self.segment = "bottom"

    def _make_shooter(self, id_="test_shooter"):
        return Shooter(id=id_, color="red", ammo=5)

    def _assert_safety(self, report):
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_all_valid_segments_success(self):
        for segment in ("bottom", "top", "left", "right"):
            shooter = self._make_shooter()
            original_id = shooter.id
            original_color = shooter.color
            original_ammo = shooter.ammo
            original_center = copy.deepcopy(self.valid_center)
            report = apply_geometry_report(
                shooter, self.valid_center, segment, self.image_size, True
            )
            self.assertTrue(report["ok"], msg=segment)
            self.assertIsNone(report["error"])
            self.assertIsInstance(report["result"], dict)
            self.assertEqual(report["result"]["segment"], segment)
            self.assertIn(report["result"]["direction"], ("up", "down", "left", "right"))
            self.assertTrue(report["result"]["verified_screen_position"])
            self.assertFalse(report["result"]["game_taps_enabled"])
            self._assert_safety(report)
            # Expected geometry mutation only; identity preserved
            self.assertEqual(shooter.id, original_id)
            self.assertEqual(shooter.color, original_color)
            self.assertEqual(shooter.ammo, original_ammo)
            self.assertFalse(shooter.accessible)
            self.assertTrue(shooter.screen_center_verified)
            self.assertEqual(self.valid_center, original_center)

    def test_none_and_empty_inputs_fail_closed(self):
        shooter = self._make_shooter()
        for bad_center in (None, (), [], (540,), (540, 1800, 1)):
            report = apply_geometry_report(
                shooter, bad_center, self.segment, self.image_size, True
            )
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("sequence of two numbers", report["error"].lower())
            self._assert_safety(report)
            # No mutation on failure
            self.assertFalse(shooter.screen_center_verified)

        report = apply_geometry_report(
            shooter, self.valid_center, None, self.image_size, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("string", report["error"].lower())
        self._assert_safety(report)

        report = apply_geometry_report(
            shooter, self.valid_center, self.segment, None, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("sequence of two numbers", report["error"].lower())
        self._assert_safety(report)

    def test_bool_nan_inf_fail_closed(self):
        shooter = self._make_shooter()
        for bad in ((True, 1800), (540, False), (nan, 1800), (540, inf), (-inf, 1)):
            report = apply_geometry_report(
                shooter, bad, self.segment, self.image_size, True
            )
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("number", report["error"].lower())
            self._assert_safety(report)
            self.assertFalse(shooter.screen_center_verified)

        report = apply_geometry_report(
            shooter, self.valid_center, True, self.image_size, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("string", report["error"].lower())
        self._assert_safety(report)

    def test_zero_negative_dimensions_fail_closed(self):
        shooter = self._make_shooter()
        for bad_size in ((0, 2220), (1080, 0), (-1, 2220), (1080, -10)):
            report = apply_geometry_report(
                shooter, self.valid_center, self.segment, bad_size, True
            )
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("invalid", report["error"].lower())
            self._assert_safety(report)
            self.assertFalse(shooter.screen_center_verified)

    def test_large_synthetic_success_no_unexpected_mutation(self):
        shooter = self._make_shooter()
        large_center = (5000, 8000)
        large_size = (10000, 15000)
        original_center = copy.deepcopy(large_center)
        original_size = copy.deepcopy(large_size)
        original_id = shooter.id
        report = apply_geometry_report(
            shooter, large_center, "left", large_size, True
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["direction"], "right")
        self.assertTrue(report["result"]["verified_screen_position"])
        self._assert_safety(report)
        self.assertEqual(large_center, original_center)
        self.assertEqual(large_size, original_size)
        self.assertEqual(shooter.id, original_id)
        self.assertFalse(shooter.accessible)

    def test_unknown_segment_and_whitespace_fail_closed(self):
        shooter = self._make_shooter()
        report = apply_geometry_report(
            shooter, self.valid_center, "diagonal", self.image_size, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("unknown", report["error"].lower())
        self._assert_safety(report)
        self.assertFalse(shooter.screen_center_verified)

        report = apply_geometry_report(
            shooter, self.valid_center, "   ", self.image_size, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("unknown", report["error"].lower())
        self._assert_safety(report)

        report = apply_geometry_report(
            shooter, self.valid_center, "Bottom", self.image_size, True
        )
        # lower() so should succeed
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["segment"], "bottom")
        self._assert_safety(report)
        self.assertTrue(shooter.screen_center_verified)

    def test_unverified_and_non_bool_position_fail_closed(self):
        shooter = self._make_shooter()
        for bad_verified in (False, None, 0, 1, "true", []):
            report = apply_geometry_report(
                shooter, self.valid_center, self.segment, self.image_size, bad_verified
            )
            self.assertFalse(report["ok"])
            self.assertIn("explicitly verified", report["error"].lower())
            self._assert_safety(report)
            self.assertFalse(shooter.screen_center_verified)

    def test_non_shooter_fail_closed_no_side_effects(self):
        for bad in (None, {}, "shooter", 1, True, Shooter):
            report = apply_geometry_report(
                bad, self.valid_center, self.segment, self.image_size, True
            )
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("shooter", report["error"].lower())
            self._assert_safety(report)


if __name__ == "__main__":
    unittest.main()
