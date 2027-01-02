"""Additional edge-case regressions for vision.median_rgb.

Pure in-memory synthetic paths and fail-closed TypeError/ValueError only.
No private fixtures, no filesystem access that succeeds, no gameplay verification claimed.
GAME_TAPS_ENABLED remains False.
"""
import unittest
from PIL import Image

from vision import median_rgb


class VisionMedianRgbEdgeCaseTests(unittest.TestCase):
    def test_rejects_non_image(self):
        with self.assertRaises(TypeError):
            median_rgb(None, 1, 1)
        with self.assertRaises(TypeError):
            median_rgb("not-an-image", 1, 1)
        with self.assertRaises(TypeError):
            median_rgb(object(), 1, 1)

    def test_rejects_non_integer_coordinates(self):
        img = Image.new("RGB", (10, 10), (100, 100, 100))
        with self.assertRaises(TypeError):
            median_rgb(img, 1.5, 1)
        with self.assertRaises(TypeError):
            median_rgb(img, 1, True)
        with self.assertRaises(TypeError):
            median_rgb(img, "1", 1)
        with self.assertRaises(TypeError):
            median_rgb(img, 1, None)

    def test_rejects_too_small_coordinates(self):
        img = Image.new("RGB", (10, 10), (100, 100, 100))
        with self.assertRaises(ValueError):
            median_rgb(img, 0, 1)
        with self.assertRaises(ValueError):
            median_rgb(img, 1, 0)
        with self.assertRaises(ValueError):
            median_rgb(img, -1, 1)

    def test_rejects_out_of_bounds(self):
        img = Image.new("RGB", (5, 5), (50, 50, 50))
        with self.assertRaises(ValueError):
            median_rgb(img, 4, 2)  # x+1 >= width
        with self.assertRaises(ValueError):
            median_rgb(img, 2, 4)
        with self.assertRaises(ValueError):
            median_rgb(img, 10, 10)

    def test_rejects_bad_image_size(self):
        class BadSize:
            def getpixel(self, pos):
                return (0, 0, 0)
            @property
            def size(self):
                return (0, 10)
        with self.assertRaises(ValueError):
            median_rgb(BadSize(), 1, 1)

        class NonTupleSize:
            def getpixel(self, pos):
                return (0, 0, 0)
            size = 42
        with self.assertRaises(TypeError):
            median_rgb(NonTupleSize(), 1, 1)

    def test_synthetic_uniform_image_returns_median(self):
        img = Image.new("RGB", (10, 10), (120, 80, 200))
        result = median_rgb(img, 5, 5)
        self.assertEqual(result, (120, 80, 200))
        # Confirm no verification flags are set or claimed
        self.assertFalse(hasattr(result, "gameplay_verified"))

    def test_synthetic_varied_neighborhood_median(self):
        # Create a small image with known center 3x3 values
        img = Image.new("RGB", (5, 5), (0, 0, 0))
        # Set a 3x3 around (2,2) to known values
        pixels = [
            (10, 20, 30), (11, 21, 31), (12, 22, 32),
            (13, 23, 33), (14, 24, 34), (15, 25, 35),
            (16, 26, 36), (17, 27, 37), (18, 28, 38),
        ]
        idx = 0
        for y in range(1, 4):
            for x in range(1, 4):
                img.putpixel((x, y), pixels[idx])
                idx += 1
        result = median_rgb(img, 2, 2)
        # Median of each channel
        self.assertEqual(result[0], 14)
        self.assertEqual(result[1], 24)
        self.assertEqual(result[2], 34)

    def test_main_taps_still_disabled(self):
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
