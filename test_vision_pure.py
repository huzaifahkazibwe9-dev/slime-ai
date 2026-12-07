"""Synthetic offline tests for vision.classify_rgb.

No private fixtures or real screenshots required. Classification remains
advisory; it does not establish gameplay colour truth.
"""

import math
import unittest

from vision import classify_rgb, median_rgb


class VisionClassifyRgbTests(unittest.TestCase):
    def test_rejects_non_sequence(self):
        with self.assertRaises(TypeError):
            classify_rgb("red")
        with self.assertRaises(TypeError):
            classify_rgb(None)
        with self.assertRaises(TypeError):
            classify_rgb(42)
        with self.assertRaises(TypeError):
            classify_rgb({"r": 255, "g": 0, "b": 0})

    def test_rejects_wrong_length(self):
        with self.assertRaises(ValueError):
            classify_rgb([255, 0])
        with self.assertRaises(ValueError):
            classify_rgb([255, 0, 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([])

    def test_rejects_non_numeric_and_bool_channels(self):
        with self.assertRaises(TypeError):
            classify_rgb([255, "0", 0])
        with self.assertRaises(TypeError):
            classify_rgb([True, 0, 0])
        with self.assertRaises(TypeError):
            classify_rgb([255, 0, None])

    def test_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            classify_rgb([float("nan"), 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([255, float("inf"), 0])

    def test_classifies_primary_colours(self):
        self.assertEqual(classify_rgb([255, 0, 0]), "red")
        self.assertEqual(classify_rgb([0, 255, 0]), "green")
        self.assertEqual(classify_rgb([0, 0, 255]), "blue")
        self.assertEqual(classify_rgb([255, 255, 0]), "yellow")
        self.assertEqual(classify_rgb([255, 0, 255]), "pink")  # hue == 300
        self.assertEqual(classify_rgb([0, 255, 255]), "cyan")

    def test_classifies_neutrals(self):
        self.assertEqual(classify_rgb([0, 0, 0]), "dark")
        self.assertEqual(classify_rgb([200, 200, 200]), "white")
        self.assertEqual(classify_rgb([100, 100, 100]), "gray")


class VisionMedianRgbTests(unittest.TestCase):
    def test_rejects_non_image(self):
        with self.assertRaises(TypeError):
            median_rgb(None, 1, 1)
        with self.assertRaises(TypeError):
            median_rgb("not-an-image", 1, 1)
        with self.assertRaises(TypeError):
            median_rgb({}, 1, 1)

    def test_rejects_non_integer_coordinates(self):
        from PIL import Image
        img = Image.new("RGB", (5, 5), (0, 0, 0))
        with self.assertRaises(TypeError):
            median_rgb(img, 1.5, 1)
        with self.assertRaises(TypeError):
            median_rgb(img, True, 1)
        with self.assertRaises(TypeError):
            median_rgb(img, 1, "1")

    def test_rejects_out_of_bounds_or_non_positive(self):
        from PIL import Image
        img = Image.new("RGB", (5, 5), (0, 0, 0))
        with self.assertRaises(ValueError):
            median_rgb(img, 0, 1)
        with self.assertRaises(ValueError):
            median_rgb(img, 1, 0)
        with self.assertRaises(ValueError):
            median_rgb(img, 4, 1)  # x+1 == 5 == width
        with self.assertRaises(ValueError):
            median_rgb(img, 1, 4)

    def test_returns_median_for_valid_neighborhood(self):
        from PIL import Image
        img = Image.new("RGB", (5, 5), (10, 20, 30))
        result = median_rgb(img, 2, 2)
        self.assertEqual(result, (10, 20, 30))


if __name__ == "__main__":
    unittest.main()
