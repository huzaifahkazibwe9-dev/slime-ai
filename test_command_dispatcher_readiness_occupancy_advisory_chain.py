#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for command_dispatcher.send_command.

Chains pure in-memory synthetic data (mocked subprocess) to readiness_coordinator.assess
and occupancy_mask.build_occupancy_mask. Confirms command dispatch remains advisory
(TAP blocked, no gameplay verification claimed), readiness diagnostic-only,
occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED and TAP_ENABLED remain
False, and fail-closed on malformed inputs. No private fixtures or device interaction.
"""

import copy
import io
import unittest
from unittest.mock import patch, MagicMock

import command_dispatcher
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-cmd-1",
        color="red",
        ammo=3,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class CommandDispatcherReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)
        self.assertFalse(command_dispatcher.TAP_ENABLED)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_synthetic_dispatch_remains_advisory_and_chains_safely(self):
        """Chain send_command -> readiness.assess -> occupancy; confirm advisory only."""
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

        # Chain to readiness on independent synthetic state
        audit = {}
        calibration = {}
        identity = {}
        firing = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready"))
        self.assertFalse(readiness.get("game_taps_enabled"))
        self.assertFalse(readiness.get("autonomous_play_ready"))
        self.assertIn("live_execution_path_implemented", readiness.get("live_execution_blockers", []))

        # Chain to occupancy_mask on independent synthetic board
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)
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

        # Readiness and occupancy also fail-closed
        with self.assertRaises(TypeError):
            assess(None, {}, {}, {}, {})
        with self.assertRaises(TypeError):
            build_occupancy_mask(None)
        with self.assertRaises(ValueError):
            build_occupancy_mask([])

        self.assertFalse(command_dispatcher.TAP_ENABLED)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
