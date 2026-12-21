#!/usr/bin/env python3
"""Additional edge-case regressions for conveyor_geometry.calculate_firing_geometry
and audit_saved_calibration.

Covers TypeError on non-string segment / non-sequence numeric pairs / bools / non-finite,
ValueError on unknown segment / non-positive dimensions, confirms advisory nature
(game_taps_enabled=False, verified flags), input non-mutation, and GAME_TAPS_ENABLED remains False.
"""

import unittest
from pathlib import Path

import conveyor_geometry


class TestConveyorGeometryEdgeCases(unittest.TestCase):
    def test_segment_must_be_string(self):
        with self.assertRaises(TypeError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, 100),
                segment=123,
                image_size=(1080, 2220),
            )
        with self.assertRaises(TypeError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, 100),
                segment=None,
                image_size=(1080, 2220),
            )

    def test_unknown_segment_rejected(self):
        with self.assertRaises(ValueError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, 100),
                segment="middle",
                image_size=(1080, 2220),
            )
        with self.assertRaises(ValueError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, 100),
                segment="",
                image_size=(1080, 2220),
            )

    def test_numeric_pairs_reject_bools_and_nonfinite(self):
        with self.assertRaises(TypeError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(True, 100),
                segment="bottom",
                image_size=(1080, 2220),
            )
        with self.assertRaises(TypeError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, float("nan")),
                segment="bottom",
                image_size=(1080, 2220),
            )
        with self.assertRaises(TypeError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, 100),
                segment="bottom",
                image_size=(float("inf"), 2220),
            )

    def test_non_positive_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, 100),
                segment="bottom",
                image_size=(0, 2220),
            )
        with self.assertRaises(ValueError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, 100),
                segment="bottom",
                image_size=(1080, -1),
            )
        with self.assertRaises(ValueError):
            conveyor_geometry.calculate_firing_geometry(
                screen_center=(100, 100),
                segment="bottom",
                image_size=(1080, 2220),
                grid_size=(0, 35),
            )

    def test_valid_call_is_advisory_and_does_not_mutate(self):
        center = [500, 1500]
        size = (1080, 2220)
        result = conveyor_geometry.calculate_firing_geometry(
            screen_center=center,
            segment="bottom",
            image_size=size,
            position_verified=True,
        )
        self.assertEqual(result["direction"], "up")
        self.assertFalse(result["game_taps_enabled"])
        self.assertTrue(result["verified_screen_position"])
        self.assertEqual(center, [500, 1500])  # not mutated
        self.assertEqual(size, (1080, 2220))

    def test_audit_rejects_non_path(self):
        with self.assertRaises(TypeError):
            conveyor_geometry.audit_saved_calibration(path=123)
        with self.assertRaises(TypeError):
            conveyor_geometry.audit_saved_calibration(path=None)

    def test_game_taps_remain_disabled(self):
        # Module-level constant if present, or just confirm function never enables
        self.assertFalse(getattr(conveyor_geometry, "GAME_TAPS_ENABLED", False))
        result = conveyor_geometry.calculate_firing_geometry(
            (100, 100), "left", (1080, 2220)
        )
        self.assertFalse(result["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
