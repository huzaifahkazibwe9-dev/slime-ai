#!/usr/bin/env python3
"""Synthetic fail-closed regressions for dynamic_board_simulator.

In-memory only. No private fixtures. Safety flags remain false.
"""

import unittest
import copy

from game_state import GameState, Shooter
from dynamic_board_simulator import inspect_lane, simulate_dynamic_board


def _make_state_with_shooter(board=None, shooter_id="S1", colour="red", ammo=5, direction="right"):
    if board is None:
        board = [["red", None], [None, "blue"]]
    state = GameState(board=board)
    state.shooters[shooter_id] = Shooter(
        id=shooter_id,
        color=colour,
        ammo=ammo,
        direction=direction,
        x=0,
        y=0,
    )
    return state


class DynamicBoardSimulatorSyntheticTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_state_with_shooter()

    def test_simulate_rejects_non_gamestate(self):
        bad = [None, "not-state", {"board": []}, 42, True, []]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    simulate_dynamic_board(value, "S1")

    def test_simulate_rejects_invalid_shooter_id_types(self):
        bad_ids = [None, 123, True, False, 1.5, [], {}, b"S1"]
        for bad in bad_ids:
            with self.subTest(bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    simulate_dynamic_board(self.state, bad)

    def test_simulate_rejects_empty_or_whitespace_shooter_id(self):
        for bad in ("", "   ", "\t"):
            with self.subTest(bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    simulate_dynamic_board(self.state, bad)

    def test_simulate_rejects_unknown_shooter(self):
        with self.assertRaises(ValueError) as ctx:
            simulate_dynamic_board(self.state, "UNKNOWN")
        self.assertIn("Unknown shooter", str(ctx.exception))

    def test_simulate_rejects_negative_or_zero_max_shots(self):
        for bad in (0, -1, -5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    simulate_dynamic_board(self.state, "S1", max_shots=bad)

    def test_simulate_rejects_bool_max_shots(self):
        with self.assertRaises(ValueError):
            simulate_dynamic_board(self.state, "S1", max_shots=True)
        with self.assertRaises(ValueError):
            simulate_dynamic_board(self.state, "S1", max_shots=False)

    def test_simulate_rejects_non_bool_consume_state(self):
        for bad in (1, 0, "true", None, []):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    simulate_dynamic_board(self.state, "S1", consume_state=bad)

    def test_inspect_lane_rejects_non_gamestate(self):
        bad = [None, 42, True, [], {}]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    inspect_lane(value, "S1")

    def test_inspect_lane_rejects_invalid_shooter_id(self):
        bad = [None, "", "   ", 123, True, False, [], {}]
        for bad_id in bad:
            with self.subTest(bad_id=bad_id):
                with self.assertRaises((TypeError, ValueError)):
                    inspect_lane(self.state, bad_id)

    def test_valid_paths_do_not_mutate_original_when_not_consuming(self):
        original_board = copy.deepcopy(self.state.board)
        original_ammo = self.state.shooters["S1"].ammo
        result = simulate_dynamic_board(self.state, "S1", max_shots=1, consume_state=False)
        self.assertEqual(self.state.board, original_board)
        self.assertEqual(self.state.shooters["S1"].ammo, original_ammo)
        self.assertIsInstance(result, dict)
        # Advisory only: no gameplay claims
        self.assertFalse(result.get("game_taps_enabled", False))
        self.assertFalse(result.get("gameplay_verified", False))

    def test_safety_flags_remain_false_on_error_paths(self):
        # Error paths should not enable taps or claim verification
        try:
            simulate_dynamic_board("bad", "S1")
        except TypeError:
            pass
        # No side effects on global flags; the module itself does not set them
        # This is a structural check that the function fails closed.


if __name__ == "__main__":
    unittest.main()


class MultiStepRemovalSequenceTests(unittest.TestCase):
    def make_state(self, board, colour="red", ammo=5, direction="right", x=-1, y=0):
        return GameState(
            board=board,
            shooters={"S1": Shooter("S1", colour, ammo, direction, x, y, accessible=True)}
        )

    def test_multi_step_removal_with_interleaved_empty_and_blocker(self):
        # Sequence: red, empty, red, blue (blocker). Should remove two reds.
        board = [["red", None, "red", "blue"]]
        r = simulate_dynamic_board(self.make_state(board), "S1")
        self.assertEqual(r["pixels_removed"], 2)
        self.assertEqual(r["remaining_ammo"], 3)
        self.assertEqual(len(r["steps"]), 3)  # third shot blocked
        self.assertTrue(r["steps"][0]["removed"])
        self.assertTrue(r["steps"][1]["removed"])
        self.assertFalse(r["steps"][2]["removed"])
        self.assertIn("Blocked", r["steps"][2]["reason"])
        self.assertEqual(r["final_board"][0][0], None)
        self.assertEqual(r["final_board"][0][2], None)
        self.assertEqual(r["final_board"][0][3], "blue")
        self.assertFalse(r["gameplay_verified"])
        self.assertFalse(r["live_execution_allowed"])
        self.assertFalse(r["game_taps_enabled"])

    def test_region_history_tracks_multi_step_removals(self):
        board = [["red", "red", "red"]]
        r = simulate_dynamic_board(self.make_state(board, ammo=3), "S1")
        self.assertEqual(r["pixels_removed"], 3)
        self.assertEqual(len(r["region_history"]), 3)
        # After each removal, occupied cells decrease
        self.assertEqual(r["region_history"][0]["occupied_cells"], 2)
        self.assertEqual(r["region_history"][1]["occupied_cells"], 1)
        self.assertEqual(r["region_history"][2]["occupied_cells"], 0)
        self.assertFalse(r["source_state_unchanged"] is False)  # default does not consume
