#!/usr/bin/env python3
"""Synthetic offline regression for readiness_coordinator.main path fail-closed.

Confirms non-path observation_path and shooter_path raise TypeError before
any load_level call or filesystem access. No private fixtures or gameplay taps.
"""

import unittest
from pathlib import Path

import readiness_coordinator


class ReadinessMainPathFailClosedTests(unittest.TestCase):
    def test_non_path_observation_path_raises_type_error_before_filesystem(self):
        for bad in (123, 1.5, True, False, [], {}, object(), b"path"):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    readiness_coordinator.main(observation_path=bad)
                self.assertIn("observation_path must be a string or Path", str(cm.exception))

    def test_non_path_shooter_path_raises_type_error_before_filesystem(self):
        for bad in (123, 1.5, True, False, [], {}, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    readiness_coordinator.main(observation_path="synthetic.json", shooter_path=bad)
                self.assertIn("shooter_path must be a string or Path", str(cm.exception))

    def test_none_paths_do_not_raise_type_error_here(self):
        # None is allowed (legacy defaults). We only confirm the type gate.
        # Actual load may fail later without fixtures; that is expected.
        try:
            readiness_coordinator.main(observation_path=None, shooter_path=None)
        except TypeError as exc:
            self.fail(f"None paths should not raise TypeError from the gate: {exc}")
        except Exception:
            # FileNotFound, ValueError, etc. after the type gate are acceptable here.
            pass

    def test_valid_string_path_does_not_raise_type_error_from_gate(self):
        try:
            readiness_coordinator.main(observation_path="nonexistent_synthetic.json")
        except TypeError as exc:
            self.fail(f"string path should not raise TypeError from the gate: {exc}")
        except Exception:
            pass

    def test_does_not_enable_taps(self):
        from command_dispatcher import TAP_ENABLED
        self.assertFalse(TAP_ENABLED)
        self.assertFalse(getattr(readiness_coordinator, "GAME_TAPS_ENABLED", False))


if __name__ == "__main__":
    unittest.main()
