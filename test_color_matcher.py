import unittest
import math

from color_matcher import rgb_distance


class RgbDistanceTests(unittest.TestCase):
    def test_identical_vectors_return_zero(self):
        self.assertEqual(rgb_distance([10, 20, 30], [10, 20, 30]), 0.0)

    def test_known_euclidean_distance(self):
        # Distance between (0,0,0) and (3,4,0) is 5
        self.assertAlmostEqual(rgb_distance([0, 0, 0], [3, 4, 0]), 5.0)
        self.assertAlmostEqual(rgb_distance([255, 0, 0], [0, 0, 0]), 255.0)

    def test_accepts_tuples_and_lists(self):
        self.assertEqual(rgb_distance((1, 2, 3), [1, 2, 3]), 0.0)

    def test_rejects_wrong_length(self):
        with self.assertRaises(ValueError):
            rgb_distance([1, 2], [1, 2, 3])
        with self.assertRaises(ValueError):
            rgb_distance([1, 2, 3, 4], [1, 2, 3])

    def test_rejects_non_sequence(self):
        with self.assertRaises(ValueError):
            rgb_distance("abc", [1, 2, 3])
        with self.assertRaises(ValueError):
            rgb_distance(None, [1, 2, 3])

    def test_rejects_boolean_channels(self):
        with self.assertRaises(ValueError):
            rgb_distance([True, 0, 0], [0, 0, 0])
        with self.assertRaises(ValueError):
            rgb_distance([1, False, 0], [1, 0, 0])

    def test_rejects_non_numeric(self):
        with self.assertRaises(ValueError):
            rgb_distance(["a", 0, 0], [0, 0, 0])
        with self.assertRaises(ValueError):
            rgb_distance([1, None, 0], [1, 0, 0])

    def test_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            rgb_distance([float("nan"), 0, 0], [0, 0, 0])
        with self.assertRaises(ValueError):
            rgb_distance([0, float("inf"), 0], [0, 0, 0])
        with self.assertRaises(ValueError):
            rgb_distance([0, 0, float("-inf")], [0, 0, 0])


if __name__ == "__main__":
    unittest.main()
