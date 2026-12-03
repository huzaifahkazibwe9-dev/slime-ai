"""Synthetic offline tests for vision.classify_rgb.

No private fixtures or real screenshots required. Classification remains
advisory; it does not establish gameplay colour truth.
"""

import math
import unittest

from vision import classify_rgb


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


if __name__ == "__main__":
    unittest.main()
