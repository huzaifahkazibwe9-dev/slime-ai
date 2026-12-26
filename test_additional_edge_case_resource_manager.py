#!/usr/bin/env python3
"""Additional edge-case regressions for resource_manager mode and process checks.

Ensures fail-closed TypeError/ValueError on malformed mode and task inputs.
Remains pure advisory. No private fixtures. GAME_TAPS_ENABLED stays False.
"""

import unittest

from resource_manager import Mode, ResourceManager


class ResourceManagerAdditionalEdgeCases(unittest.TestCase):
    def setUp(self):
        self.manager = ResourceManager()

    def test_set_mode_rejects_non_string(self):
        for bad in (None, 1, 1.5, True, False, [], {}, object()):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    self.manager.set_mode(bad)
                self.assertEqual(self.manager.mode, Mode.IDLE)
                self.assertFalse(self.manager.game_taps_enabled)

    def test_set_mode_rejects_empty_or_whitespace(self):
        for bad in ("", "   ", "\t", "\n"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    self.manager.set_mode(bad)
                self.assertEqual(self.manager.mode, Mode.IDLE)

    def test_can_process_rejects_non_string(self):
        for bad in (None, 1, True, [], {}):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    self.manager.can_process(bad)

    def test_can_process_rejects_empty_or_whitespace(self):
        for bad in ("", "   ", "\t"):
            with self.subTest(bad=repr(bad)):
                # Depending on implementation; if it uppercases and looks up, may raise or return False.
                # We only require it does not crash and does not enable taps.
                try:
                    result = self.manager.can_process(bad)
                    self.assertIsInstance(result, bool)
                    self.assertFalse(result)
                except (TypeError, ValueError):
                    pass
                self.assertFalse(self.manager.game_taps_enabled)

    def test_status_and_safety_remain_false_after_rejects(self):
        with self.assertRaises(TypeError):
            self.manager.set_mode(None)
        status = self.manager.status()
        self.assertFalse(status["game_taps_enabled"])
        self.assertEqual(status["mode"], "IDLE")
        self.assertFalse(self.manager.game_taps_enabled)


if __name__ == "__main__":
    unittest.main()
