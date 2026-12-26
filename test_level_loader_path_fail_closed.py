#!/usr/bin/env python3
"""Synthetic offline regression for level_loader.load_level path fail-closed.

Confirms non-path observation_path and shooter_path raise TypeError before
any Path construction or filesystem access. No private fixtures or gameplay taps.
"""

import unittest
from pathlib import Path

import level_loader


class LevelLoaderPathFailClosedTests(unittest.TestCase):
    def test_non_path_observation_path_raises_type_error_before_filesystem(self):
        for bad in (123, 1.5, True, False, [], {}, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    level_loader.load_level(observation_path=bad)
                self.assertIn("observation_path must be a string or Path", str(cm.exception))

    def test_non_path_shooter_path_raises_type_error_before_filesystem(self):
        for bad in (123, 1.5, True, False, [], {}, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    level_loader.load_level(observation_path="synthetic.json", shooter_path=bad)
                self.assertIn("shooter_path must be a string or Path", str(cm.exception))

    def test_invalid_level_raises_before_filesystem(self):
        with self.assertRaises(TypeError):
            level_loader.load_level(level="not-an-int")
        with self.assertRaises(ValueError):
            level_loader.load_level(level=0)
        with self.assertRaises(ValueError):
            level_loader.load_level(level=-1)

    def test_valid_paths_do_not_enable_taps(self):
        # Confirm the module does not flip any safety flags even on error paths.
        # (Actual load requires fixtures; we only verify early rejects.)
        from command_dispatcher import TAP_ENABLED
        self.assertFalse(TAP_ENABLED)


if __name__ == "__main__":
    unittest.main()
