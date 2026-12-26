#!/usr/bin/env python3
"""Additional edge-case regressions for screenshot_diff pure helpers.

Fail-closed TypeError/ValueError on board_geometry (bad size), cell_sample
(bad bounds/col/row), colour_difference (bad sequences/non-finite).
Pure synthetic valid path leaves no side effects and makes no verification
claims. GAME_TAPS_ENABLED remains False. Offline/advisory only.
No private fixtures. No gameplay taps.
"""

import unittest
import math
from types import SimpleNamespace

from screenshot_diff import board_geometry, cell_sample, colour_difference
import main


class _FakeImage:
    """Minimal object with a size attribute for geometry tests."""

    def __init__(self, size):
        self.size = size

    def crop(self, box):
        # Return a dummy that yields a few pixels for valid cell_sample.
        class _Crop:
            def get_flattened_data(self):
                return [(10, 20, 30), (11, 21, 31)]

            def getdata(self):
                return [(10, 20, 30), (11, 21, 31)]

        return _Crop()


class AdditionalScreenshotDiffEdgeCases(unittest.TestCase):
    def test_board_geometry_rejects_bad_image_or_size(self):
        for bad in (None, [], "str", 1, True, SimpleNamespace(), _FakeImage(None), _FakeImage((1,)), _FakeImage((1, 2, 3)), _FakeImage((-1, 10)), _FakeImage((10, True)), _FakeImage((float("nan"), 10)), _FakeImage((0, 10))):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises((TypeError, ValueError)):
                    board_geometry(bad)
        # Valid
        geom = board_geometry(_FakeImage((1080, 2220)))
        self.assertEqual(len(geom), 4)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_cell_sample_rejects_bad_bounds_or_indices(self):
        img = _FakeImage((1080, 2220))
        good_bounds = board_geometry(img)
        for bad_bounds in (None, [], (1, 2, 3), (1, 2, 3, 4, 5), (1, 2, True, 4), (1, 2, float("nan"), 4), (10, 10, 5, 20), (0, 0, 0, 10)):
            with self.subTest(bounds=bad_bounds):
                with self.assertRaises((TypeError, ValueError)):
                    cell_sample(img, bad_bounds, 0, 0)
        for bad_col in (True, -1, 35, 1.5, None, "0"):
            with self.subTest(col=bad_col):
                with self.assertRaises((TypeError, ValueError)):
                    cell_sample(img, good_bounds, bad_col, 0)
        for bad_row in (True, -1, 35, 1.5, None):
            with self.subTest(row=bad_row):
                with self.assertRaises((TypeError, ValueError)):
                    cell_sample(img, good_bounds, 0, bad_row)
        # Valid sample returns a 3-tuple of numbers
        sample = cell_sample(img, good_bounds, 0, 0)
        self.assertEqual(len(sample), 3)
        self.assertTrue(all(isinstance(c, (int, float)) and math.isfinite(c) for c in sample))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_colour_difference_rejects_bad_sequences(self):
        good = (10, 20, 30)
        for bad in (None, [], (1, 2), (1, 2, 3, 4), (1, 2, True), (1, 2, float("nan")), (1, 2, float("inf")), (1, 2, "3"), "rgb"):
            with self.subTest(bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    colour_difference(bad, good)
                with self.assertRaises((TypeError, ValueError)):
                    colour_difference(good, bad)
        # Valid
        diff = colour_difference((0, 0, 0), (3, 0, 0))
        self.assertEqual(diff, 1.0)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
