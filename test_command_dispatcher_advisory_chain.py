#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for command_dispatcher.send_command.

Uses only in-memory synthetic data and mocks. Does not enable gameplay taps and
does not depend on private Level 39 fixtures, real devices, or MacroDroid.
"""

import copy
import io
import unittest
from unittest.mock import patch, MagicMock

import command_dispatcher
from occupancy_mask import build_occupancy_mask
import main


class CommandDispatcherAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.occupancy_board = [
            ["red", "blue"],
            ["green", "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        # Ensure TAP remains disabled for the duration of each test
        self.assertFalse(command_dispatcher.TAP_ENABLED)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_tap_blocked_and_allowed_path_advisory_chain(self):
        # TAP must remain blocked offline
        with patch("sys.stdout", new_callable=io.StringIO) as fake_out:
            result = command_dispatcher.send_command("TAP")
            self.assertFalse(result)
            self.assertIn("BLOCKED: Game tapping is not enabled.", fake_out.getvalue())

        # Allowed non-gameplay command path (mocked subprocess — no device)
        with patch("command_dispatcher.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stderr="")
            with patch("sys.stdout", new_callable=io.StringIO):
                result = command_dispatcher.send_command("PING")
            self.assertTrue(result)
            mock_run.assert_called_once()

        # Chain to occupancy_mask on independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 2)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false after the chain
        self.assertFalse(command_dispatcher.TAP_ENABLED)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(None)
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(123)
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(["PING"])
        with self.assertRaises(TypeError):
            command_dispatcher.send_command(True)

        # Empty / whitespace-only command is rejected (returns False, no raise)
        with patch("sys.stdout", new_callable=io.StringIO) as fake_out:
            self.assertFalse(command_dispatcher.send_command(""))
            self.assertFalse(command_dispatcher.send_command("   "))
            self.assertIn("REJECTED: Empty command.", fake_out.getvalue())

        # Unknown command rejected
        with patch("sys.stdout", new_callable=io.StringIO) as fake_out:
            self.assertFalse(command_dispatcher.send_command("UNKNOWN"))
            self.assertIn("REJECTED: Unknown command:", fake_out.getvalue())

        # TAP remains blocked even if casing/whitespace varies
        with patch("sys.stdout", new_callable=io.StringIO) as fake_out:
            self.assertFalse(command_dispatcher.send_command("  tap  "))
            self.assertIn("BLOCKED: Game tapping is not enabled.", fake_out.getvalue())

        self.assertFalse(command_dispatcher.TAP_ENABLED)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
