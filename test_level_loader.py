import unittest
from pathlib import Path

from level_loader import load_level


class LevelLoaderTests(unittest.TestCase):
    def test_rejects_non_integer_level(self):
        with self.assertRaises(TypeError):
            load_level(level="39")

    def test_rejects_negative_level(self):
        with self.assertRaises(ValueError):
            load_level(level=-1)

    def test_rejects_zero_level(self):
        with self.assertRaises(ValueError):
            load_level(level=0)

    def test_rejects_non_path_like_observation(self):
        with self.assertRaises(TypeError):
            load_level(level=39, observation_path=123)


if __name__ == "__main__":
    unittest.main()
