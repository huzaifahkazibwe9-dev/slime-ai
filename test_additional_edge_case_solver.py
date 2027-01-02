#!/usr/bin/env python3
"""Additional edge-case regressions for solver.simulate_shot.

Fail-closed TypeError on non-GameState and malformed shooter_id.
Pure synthetic paths exercise unknown shooter, missing/invalid ammo,
invalid direction, unrevealed invalid colour, matching removal, blocking,
and no-target cases. Source state is mutated only on successful removal
(as expected for the simulator). No gameplay verification flags exist or
are claimed. GAME_TAPS_ENABLED remains False. Offline/advisory only.
No private fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from solver import simulate_shot, ShotResult


def _state_with_shooter(ammo=5, direction="right", color="red", revealed=True, x=-1, y=0):
    board = [
        [None, "red", None],
        [None, None, None],
    ]
    shooters = {
        "R1": Shooter("R1", color, ammo, direction, x, y, revealed=revealed)
    }
    return GameState(board=board, shooters=shooters)


class AdditionalEdgeCaseSolverTests(unittest.TestCase):
    def test_simulate_shot_rejects_non_gamestate(self):
        for bad in (None, "state", 42, {}, [], True):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    simulate_shot(bad, "R1")

    def test_simulate_shot_rejects_malformed_shooter_id(self):
        state = _state_with_shooter()
        for bad in (None, "", "   ", True, False, 1, 3.14, [], {}):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    simulate_shot(state, bad)

    def test_unknown_shooter_returns_not_fired(self):
        state = _state_with_shooter()
        result = simulate_shot(state, "UNKNOWN")
        self.assertIsInstance(result, ShotResult)
        self.assertFalse(result.fired)
        self.assertFalse(result.removed)
        self.assertEqual(result.reason, "Unknown shooter")
        # State unmutated
        self.assertEqual(state.board[0][1], "red")
        self.assertEqual(state.shooters["R1"].ammo, 5)

    def test_none_ammo_returns_not_fired(self):
        state = _state_with_shooter(ammo=None)
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "Ammunition is unknown")
        self.assertEqual(state.board[0][1], "red")

    def test_invalid_ammo_types_and_negative_return_not_fired(self):
        for bad_ammo in (True, False, 1.5, -1, "5"):
            state = _state_with_shooter(ammo=bad_ammo)
            result = simulate_shot(state, "R1")
            self.assertFalse(result.fired)
            self.assertIn(result.reason, ("Invalid ammunition", "No ammunition"))
            self.assertEqual(state.board[0][1], "red")

    def test_zero_ammo_returns_not_fired(self):
        state = _state_with_shooter(ammo=0)
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "No ammunition")
        self.assertEqual(state.board[0][1], "red")

    def test_invalid_direction_returns_not_fired(self):
        state = _state_with_shooter(direction="diagonal")
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "Invalid direction")
        self.assertEqual(state.board[0][1], "red")

    def test_revealed_invalid_colour_returns_not_fired(self):
        for bad_color in ("", "   ", None, 1, True):
            state = _state_with_shooter(color=bad_color, revealed=True)
            result = simulate_shot(state, "R1")
            self.assertFalse(result.fired)
            self.assertEqual(result.reason, "Invalid colour")
            self.assertEqual(state.board[0][1], "red")

    def test_matching_shot_removes_pixel_and_decrements_ammo(self):
        state = _state_with_shooter()
        original_ammo = state.shooters["R1"].ammo
        result = simulate_shot(state, "R1")
        self.assertTrue(result.fired)
        self.assertTrue(result.removed)
        self.assertEqual(result.position, (1, 0))
        self.assertEqual(result.reason, "Matching pixel removed")
        self.assertIsNone(state.board[0][1])
        self.assertEqual(state.shooters["R1"].ammo, original_ammo - 1)

    def test_blocking_different_colour_does_not_remove(self):
        board = [["blue", "red", None]]
        shooters = {"R1": Shooter("R1", "red", 5, "right", -1, 0)}
        state = GameState(board=board, shooters=shooters)
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertFalse(result.removed)
        self.assertEqual(result.position, (0, 0))
        self.assertEqual(result.reason, "Blocked by another colour")
        self.assertEqual(state.board[0][0], "blue")
        self.assertEqual(state.board[0][1], "red")
        self.assertEqual(state.shooters["R1"].ammo, 5)

    def test_no_reachable_pixel(self):
        board = [[None, None, None]]
        shooters = {"R1": Shooter("R1", "red", 5, "right", -1, 0)}
        state = GameState(board=board, shooters=shooters)
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "No reachable pixel")
        self.assertEqual(state.shooters["R1"].ammo, 5)

    def test_successive_shots_work(self):
        board = [["red", "red"]]
        shooters = {"R1": Shooter("R1", "red", 5, "right", -1, 0)}
        state = GameState(board=board, shooters=shooters)
        first = simulate_shot(state, "R1")
        second = simulate_shot(state, "R1")
        self.assertTrue(first.removed and second.removed)
        self.assertEqual(state.board, [[None, None]])
        self.assertEqual(state.shooters["R1"].ammo, 3)

    def test_unrevealed_skips_colour_check(self):
        # Unrevealed shooters may have None colour; should still be able to attempt.
        board = [[None, "red"]]
        shooters = {"R1": Shooter("R1", None, 5, "right", -1, 0, revealed=False)}
        state = GameState(board=board, shooters=shooters)
        result = simulate_shot(state, "R1")
        # Colour is None, so it cannot match "red"
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "Blocked by another colour")
        self.assertEqual(state.shooters["R1"].ammo, 5)


if __name__ == "__main__":
    unittest.main()
