#!/usr/bin/env python3
"""Additional edge-case regressions for colour_mapping_auditor.distance and related helpers.

Ensures fail-closed TypeError/ValueError on malformed RGB inputs.
Remains pure advisory. No private fixtures. GAME_TAPS_ENABLED stays False.
"""

import math
import unittest

from colour_mapping_auditor import distance, _valid_rgb


class ColourMappingDistanceEdgeCases(unittest.TestCase):
    def test_distance_rejects_non_sequence(self):
        for bad in (None, 1, 1.5, True, "rgb", object()):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    distance(bad, (1, 2, 3))
                with self.assertRaises(TypeError):
                    distance((1, 2, 3), bad)

    def test_distance_rejects_wrong_length(self):
        with self.assertRaises(ValueError):
            distance((1, 2), (1, 2, 3))
        with self.assertRaises(ValueError):
            distance((1, 2, 3, 4), (1, 2, 3))

    def test_distance_rejects_bool_channels(self):
        with self.assertRaises(TypeError):
            distance((True, 0, 0), (1, 2, 3))
        with self.assertRaises(TypeError):
            distance((1, 2, 3), (False, 0, 0))

    def test_distance_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            distance((1, float("nan"), 3), (1, 2, 3))
        with self.assertRaises(ValueError):
            distance((1, 2, 3), (float("inf"), 2, 3))
        with self.assertRaises(ValueError):
            distance((1, 2, float("-inf")), (1, 2, 3))

    def test_distance_accepts_valid_finite(self):
        self.assertAlmostEqual(distance((0, 0, 0), (3, 0, 0)), 3.0)
        self.assertAlmostEqual(distance((1, 2, 3), (1, 2, 3)), 0.0)

    def test_valid_rgb_rejects_invalid(self):
        self.assertFalse(_valid_rgb(None))
        self.assertFalse(_valid_rgb((1, 2)))
        self.assertFalse(_valid_rgb((True, 0, 0)))
        self.assertFalse(_valid_rgb((1, float("nan"), 3)))
        self.assertTrue(_valid_rgb((1, 2, 3)))
        self.assertTrue(_valid_rgb((1.0, 2.5, 0)))


if __name__ == "__main__":
    unittest.main()
