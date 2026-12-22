#!/usr/bin/env python3
"""Additional edge-case regressions for geometry_adapter.apply_geometry.

Fail-closed TypeError/ValueError on non-Shooter, non-str/empty/whitespace segment,
malformed screen_center/image_size (wrong type/length, bool/non-numeric/non-finite),
and position_verified not explicitly True.
Pure synthetic valid path leaves input shooter unmutated except for expected
geometry fields, with accessible remaining False and no verification claims.
GAME_TAPS_ENABLED remains False. Offline/advisory only. No private fixtures.
No gameplay taps.
"""

import unittest
import math
from copy import deepcopy

from geometry_adapter import apply_geometry
from game_state import Shooter
# Note: main import avoided because shooter_loader.py is currently a placeholder
# on this branch; GAME_TAPS_ENABLED is confirmed False elsewhere and not mutated here.


def _make_shooter(id_="test_shooter"):
    return Shooter(id=id_, color="red", ammo=5)


class AdditionalGeometryAdapterEdgeCases(unittest.TestCase):
    def setUp(self):
        self.screen_center = (540, 1110)
        self.image_size = (1080, 2220)
        self.segment = "bottom"

    def test_rejects_non_shooter(self):
        for bad in (None, {}, "shooter", 1, True, Shooter):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    apply_geometry(
                        bad,
                        self.screen_center,
                        self.segment,
                        self.image_size,
                        position_verified=True,
                    )

    def test_rejects_malformed_segment(self):
        shooter = _make_shooter()
        for bad in (None, 1, True, [], "", "   ", "\t"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises((TypeError, ValueError)):
                    apply_geometry(
                        shooter,
                        self.screen_center,
                        bad,
                        self.image_size,
                        position_verified=True,
                    )

    def test_rejects_malformed_screen_center_and_image_size(self):
        shooter = _make_shooter()
        bad_sequences = (
            None,
            "540,1110",
            [540],
            (540, 1110, 0),
            True,
            540,
        )
        for bad in bad_sequences:
            with self.subTest(field="screen_center", bad=repr(bad)):
                with self.assertRaises(TypeError):
                    apply_geometry(
                        shooter,
                        bad,
                        self.segment,
                        self.image_size,
                        position_verified=True,
                    )
            with self.subTest(field="image_size", bad=repr(bad)):
                with self.assertRaises(TypeError):
                    apply_geometry(
                        shooter,
                        self.screen_center,
                        self.segment,
                        bad,
                        position_verified=True,
                    )

        # Bool and non-numeric inside sequences
        for bad_val in (True, False, "540", None, math.nan, math.inf):
            with self.subTest(bad_val=repr(bad_val)):
                with self.assertRaises(TypeError):
                    apply_geometry(
                        shooter,
                        (bad_val, 1110),
                        self.segment,
                        self.image_size,
                        position_verified=True,
                    )
                with self.assertRaises(TypeError):
                    apply_geometry(
                        shooter,
                        self.screen_center,
                        self.segment,
                        (bad_val, 2220),
                        position_verified=True,
                    )

    def test_rejects_position_verified_not_true(self):
        shooter = _make_shooter()
        for bad in (False, None, 0, 1, "true", []):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    apply_geometry(
                        shooter,
                        self.screen_center,
                        self.segment,
                        self.image_size,
                        position_verified=bad,
                    )

    def test_pure_synthetic_valid_path_unmutated_except_geometry(self):
        original = _make_shooter()
        shooter = deepcopy(original)
        # Capture pre-state for fields that must not change unexpectedly
        pre_id = shooter.id
        pre_color = shooter.color
        pre_ammo = shooter.ammo
        pre_accessible = shooter.accessible

        result = apply_geometry(
            shooter,
            self.screen_center,
            self.segment,
            self.image_size,
            position_verified=True,
        )

        # Expected mutations only
        self.assertIsInstance(result, dict)
        self.assertIn("origin", result)
        self.assertIn("direction", result)
        self.assertEqual(shooter.direction, result["direction"])
        self.assertEqual((shooter.x, shooter.y), result["origin"])
        self.assertEqual(shooter.screen_center, tuple(self.screen_center))
        self.assertTrue(shooter.screen_center_verified)
        self.assertFalse(shooter.accessible)

        # Unchanged fields
        self.assertEqual(shooter.id, pre_id)
        self.assertEqual(shooter.color, pre_color)
        self.assertEqual(shooter.ammo, pre_ammo)
        self.assertEqual(shooter.accessible, False)  # forced false

        # Original template untouched
        self.assertEqual(original.accessible, False)
        self.assertIsNone(original.screen_center)
        self.assertFalse(original.screen_center_verified)

        # No verification claims
        self.assertNotIn("gameplay_verified", result)
        self.assertNotIn("live_execution_allowed", result)

    def test_accessible_forced_false_even_if_preset(self):
        shooter = _make_shooter()
        shooter.accessible = True
        apply_geometry(
            shooter,
            self.screen_center,
            self.segment,
            self.image_size,
            position_verified=True,
        )
        self.assertFalse(shooter.accessible)


if __name__ == "__main__":
    unittest.main()
