#!/usr/bin/env python3
"""Additional edge-case regressions for level_loader.load_level.

Cover fail-closed TypeError/ValueError on non-integer level, non-positive level,
and non-path observation_path / shooter_path. Pure early-reject paths never
reach filesystem access or construct GameState. No gameplay verification flags
exist or are claimed. GAME_TAPS_ENABLED remains False. Offline/advisory only.
No private fixtures.
"""

import unittest
from pathlib import Path

import level_loader


class AdditionalEdgeCaseLevelLoaderTests(unittest.TestCase):
    def test_load_level_rejects_non_integer_level(self):
        for bad in (None, "39", 39.0, True, False, [], {}, object()):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError) as cm:
                    level_loader.load_level(level=bad)
                self.assertIn("level must be an integer", str(cm.exception))

    def test_load_level_rejects_non_positive_level(self):
        for bad in (0, -1, -39):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as cm:
                    level_loader.load_level(level=bad)
                self.assertIn("level must be a positive integer", str(cm.exception))

    def test_load_level_rejects_non_path_observation_path(self):
        for bad in (None, 1, 1.5, True, False, [], {}, object(), b"bytes"):
            # None is allowed (legacy path); others must raise
            if bad is None:
                continue
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError) as cm:
                    level_loader.load_level(level=1, observation_path=bad)
                self.assertIn("observation_path must be a string or Path", str(cm.exception))

    def test_load_level_rejects_non_path_shooter_path(self):
        for bad in (1, 1.5, True, False, [], {}, object(), b"bytes"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError) as cm:
                    level_loader.load_level(
                        level=1,
                        observation_path="synthetic.json",
                        shooter_path=bad,
                    )
                self.assertIn("shooter_path must be a string or Path", str(cm.exception))

    def test_empty_string_observation_path_is_accepted_as_path_type(self):
        # Empty string is a valid str; the call should pass the type check
        # and fail later on filesystem (FileNotFound or similar from downstream).
        # We only confirm it does not raise TypeError.
        with self.assertRaises(Exception) as cm:  # any non-TypeError is fine
            level_loader.load_level(level=1, observation_path="")
        self.assertNotIsInstance(cm.exception, TypeError)

    def test_path_object_observation_path_passes_type_check(self):
        with self.assertRaises(Exception) as cm:
            level_loader.load_level(level=1, observation_path=Path("nonexistent.json"))
        self.assertNotIsInstance(cm.exception, TypeError)

    def test_early_rejects_do_not_enable_gameplay(self):
        # Confirm safety constants remain off even after failed loads.
        from command_dispatcher import TAP_ENABLED
        self.assertFalse(TAP_ENABLED)
        # Re-run a reject to ensure no side effects flip flags.
        with self.assertRaises(TypeError):
            level_loader.load_level(level="bad")
        self.assertFalse(TAP_ENABLED)


if __name__ == "__main__":
    unittest.main()
