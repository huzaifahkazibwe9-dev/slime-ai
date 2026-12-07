#!/usr/bin/env python3
"""Synthetic offline regression for readiness_coordinator.read_json fail-closed.

Confirms non-string names raise TypeError before any Path construction or
filesystem access. No private fixtures or gameplay taps.
"""

import unittest
from pathlib import Path

import readiness_coordinator as readiness


class ReadinessReadJsonFailClosedTests(unittest.TestCase):
    def test_non_string_name_raises_type_error_before_filesystem(self):
        for bad in (None, 123, 1.5, True, False, [], {}, Path, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    readiness.read_json(bad)
                self.assertIn("name must be a string", str(cm.exception))

    def test_valid_missing_name_returns_default_without_side_effects(self):
        # Missing file returns default; does not create files or enable taps.
        result = readiness.read_json("nonexistent-synthetic-offline.json", default={"advisory": True})
        self.assertEqual(result, {"advisory": True})
        # Minimal assess call with a properly initialised state-like object
        from game_state import GameState
        board = [["red"] * 2 for _ in range(2)]
        state = GameState(board=board, shooters={}, level=1)
        state.colour_mappings_verified = False
        assessed = readiness.assess(state, {}, {}, {}, {})
        self.assertFalse(assessed.get("game_taps_enabled", True))
        self.assertFalse(assessed.get("autonomous_play_ready", True))


if __name__ == "__main__":
    unittest.main()
