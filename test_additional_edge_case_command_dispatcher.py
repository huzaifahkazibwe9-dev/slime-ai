#!/usr/bin/env python3
"""Additional edge-case regressions for command_dispatcher (offline/advisory only).

Confirms fail-closed TypeError on non-string, empty/whitespace rejection,
TAP always blocked (TAP_ENABLED remains False), unknown commands rejected,
subprocess never invoked for rejected commands, and OSError/FileNotFoundError
on missing Android tools is caught and returns False without crashing.
No gameplay taps are enabled. GAME_TAPS_ENABLED / TAP_ENABLED remain False.
"""

import unittest
from unittest.mock import patch, MagicMock

import command_dispatcher


class TestCommandDispatcherEdgeCases(unittest.TestCase):
    def setUp(self):
        self.assertFalse(command_dispatcher.TAP_ENABLED)

    def test_non_string_raises_type_error(self):
        for bad in (None, 1, 1.5, True, False, [], {}, object()):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    command_dispatcher.send_command(bad)

    def test_empty_and_whitespace_rejected(self):
        for empty in ("", "   ", "\t", "\n", " \t \n "):
            with self.subTest(empty=repr(empty)):
                with patch("command_dispatcher.subprocess.run") as mock_run:
                    result = command_dispatcher.send_command(empty)
                    self.assertFalse(result)
                    mock_run.assert_not_called()

    def test_tap_always_blocked(self):
        for tap in ("TAP", "tap", " Tap ", "TAP\n"):
            with self.subTest(tap=repr(tap)):
                with patch("command_dispatcher.subprocess.run") as mock_run:
                    result = command_dispatcher.send_command(tap)
                    self.assertFalse(result)
                    mock_run.assert_not_called()
        self.assertFalse(command_dispatcher.TAP_ENABLED)

    def test_unknown_command_rejected(self):
        for unknown in ("UNKNOWN", "FIRE", "SHOOT", "BUY", "PURCHASE", "ENABLE_TAPS"):
            with self.subTest(unknown=unknown):
                with patch("command_dispatcher.subprocess.run") as mock_run:
                    result = command_dispatcher.send_command(unknown)
                    self.assertFalse(result)
                    mock_run.assert_not_called()

    def test_allowed_command_attempts_subprocess_but_fails_without_android(self):
        with patch("command_dispatcher.subprocess.run") as mock_run:
            mock_result = MagicMock()
            mock_result.returncode = 1
            mock_result.stderr = "am: not found"
            mock_run.return_value = mock_result
            result = command_dispatcher.send_command("PING")
            self.assertFalse(result)
            mock_run.assert_called_once()
            args = mock_run.call_args[0][0]
            self.assertIn("PING", args)
            self.assertNotIn("TAP", args)

    def test_missing_android_tool_fails_closed(self):
        with patch("command_dispatcher.subprocess.run") as mock_run:
            mock_run.side_effect = FileNotFoundError("No such file or directory: 'am'")
            result = command_dispatcher.send_command("PING")
            self.assertFalse(result)
            mock_run.assert_called_once()

    def test_timeout_fails_closed(self):
        with patch("command_dispatcher.subprocess.run") as mock_run:
            mock_run.side_effect = command_dispatcher.subprocess.TimeoutExpired(cmd="am", timeout=5)
            result = command_dispatcher.send_command("STATUS")
            self.assertFalse(result)

    def test_system_status_prints_disabled(self):
        with patch("builtins.print"):
            result = command_dispatcher.system_status()
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("game_taps_enabled"))
        self.assertFalse(result.get("live_execution_allowed"))
        self.assertFalse(result.get("gameplay_verified"))
        self.assertFalse(result.get("tap_enabled"))
        self.assertFalse(command_dispatcher.TAP_ENABLED)

    def test_inputs_not_mutated_and_safety_flag_unchanged(self):
        original = command_dispatcher.TAP_ENABLED
        with patch("command_dispatcher.subprocess.run") as mock_run:
            mock_run.side_effect = FileNotFoundError("am")
            result = command_dispatcher.send_command("PING")
            self.assertFalse(result)
        self.assertIs(command_dispatcher.TAP_ENABLED, original)
        self.assertFalse(command_dispatcher.TAP_ENABLED)


if __name__ == "__main__":
    unittest.main()
