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

    def test_rejects_non_path_like_shooter(self):
        with self.assertRaises(TypeError):
            load_level(level=39, shooter_path=456)

    def test_default_load_raises_file_not_found_without_private_data(self):
        """Public repository has no Level 39 vision data; must fail closed."""
        with self.assertRaises(FileNotFoundError):
            load_level()

    def test_rejects_nonexistent_observation_path(self):
        with self.assertRaises(FileNotFoundError):
            load_level(level=39, observation_path="/nonexistent/path/observation.json")

    def test_rejects_directory_as_observation_path(self):
        with self.assertRaises(IsADirectoryError):
            load_level(level=39, observation_path="/tmp")

if __name__ == "__main__":
    unittest.main()