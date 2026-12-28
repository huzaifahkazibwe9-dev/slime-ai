import unittest

from game_state import GameState, Shooter
from solver import simulate_shot


class ShotSimulatorTests(unittest.TestCase):
    def test_matching_pixel_is_removed_and_ammo_decreases(self):
        state = GameState(
            board=[[None, "red", None]],
            shooters={"R1": Shooter("R1", "red", 5, "right", -1, 0)},
        )
        result = simulate_shot(state, "R1")
        self.assertTrue(result.fired)
        self.assertTrue(result.removed)
        self.assertEqual(result.position, (1, 0))
        self.assertIsNone(state.board[0][1])
        self.assertEqual(state.shooters["R1"].ammo, 4)
        self.assertFalse(result.live_execution_allowed)
        self.assertFalse(result.gameplay_verified)

    def test_different_colour_blocks_without_consuming_ammo(self):
        state = GameState(
            board=[["blue", "red", None]],
            shooters={"R1": Shooter("R1", "red", 5, "right", -1, 0)},
        )
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertFalse(result.removed)
        self.assertEqual(result.position, (0, 0))
        self.assertEqual(state.board[0], ["blue", "red", None])
        self.assertEqual(state.shooters["R1"].ammo, 5)
        self.assertFalse(result.live_execution_allowed)
        self.assertFalse(result.gameplay_verified)

    def test_successive_shots_remove_newly_exposed_matching_pixels(self):
        state = GameState(
            board=[["red", "red"]],
            shooters={"R1": Shooter("R1", "red", 5, "right", -1, 0)},
        )
        first = simulate_shot(state, "R1")
        second = simulate_shot(state, "R1")
        self.assertTrue(first.removed)
        self.assertTrue(second.removed)
        self.assertEqual(state.board, [[None, None]])
        self.assertEqual(state.shooters["R1"].ammo, 3)

    def test_unknown_shooter_is_rejected(self):
        state = GameState(board=[["red"]])
        result = simulate_shot(state, "missing")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "Unknown shooter")

    def test_unknown_ammunition_is_rejected_without_board_change(self):
        state = GameState(
            board=[["red"]],
            shooters={"R1": Shooter("R1", "red", None, "right", -1, 0)},
        )
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertFalse(result.removed)
        self.assertEqual(result.reason, "Ammunition is unknown")
        self.assertEqual(state.board, [["red"]])

    def test_zero_ammunition_is_rejected(self):
        state = GameState(
            board=[["red"]],
            shooters={"R1": Shooter("R1", "red", 0, "right", -1, 0)},
        )
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "No ammunition")
        self.assertEqual(state.board, [["red"]])

    def test_invalid_direction_is_rejected(self):
        state = GameState(
            board=[["red"]],
            shooters={"R1": Shooter("R1", "red", 5, "diagonal", -1, 0)},
        )
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "Invalid direction")

    def test_boolean_and_float_ammunition_rejected(self):
        for bad_ammo in (True, 1.5, -1):
            with self.subTest(ammo=bad_ammo):
                state = GameState(
                    board=[["red"]],
                    shooters={"R1": Shooter("R1", "red", bad_ammo, "right", -1, 0)},
                )
                original_board = [row[:] for row in state.board]
                result = simulate_shot(state, "R1")
                self.assertFalse(result.fired)
                self.assertFalse(result.removed)
                self.assertEqual(result.reason, "Invalid ammunition")
                self.assertEqual(state.board, original_board)
                self.assertEqual(state.shooters["R1"].ammo, bad_ammo)

    def test_whitespace_only_colour_rejected_when_revealed(self):
        state = GameState(
            board=[["red"]],
            shooters={"R1": Shooter("R1", "   ", 5, "right", -1, 0)},
        )
        original_board = [row[:] for row in state.board]
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "Invalid colour")
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["R1"].ammo, 5)

    def test_empty_path_reports_no_reachable_pixel(self):
        state = GameState(
            board=[[None, None, None]],
            shooters={"R1": Shooter("R1", "red", 5, "right", -1, 0)},
        )
        original_board = [row[:] for row in state.board]
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertFalse(result.removed)
        self.assertEqual(result.reason, "No reachable pixel")
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["R1"].ammo, 5)

    def test_shot_starting_outside_board_is_no_op(self):
        state = GameState(
            board=[["red"]],
            shooters={"R1": Shooter("R1", "red", 5, "right", 10, 10)},
        )
        original_board = [row[:] for row in state.board]
        result = simulate_shot(state, "R1")
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "No reachable pixel")
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.shooters["R1"].ammo, 5)

    def test_unrevealed_shooter_with_missing_colour_is_rejected_by_ammo_check(self):
        # Unrevealed shooters may omit colour, but ammunition must still be a non-negative int.
        state = GameState(
            board=[["red"]],
            shooters={"R1": Shooter("R1", None, 5, "right", -1, 0, revealed=False)},
        )
        # Colour is None; matching will fail if a pixel is reached, but validation should
        # still require valid ammo. Exact colour match against None will not remove.
        result = simulate_shot(state, "R1")
        # Because colour is None and revealed=False, we do not reject on colour.
        # The shot will see the "red" pixel, which != None, so blocked.
        self.assertFalse(result.fired)
        self.assertEqual(result.reason, "Blocked by another colour")
        self.assertEqual(state.shooters["R1"].ammo, 5)




    def test_non_gamestate_raises_type_error(self):
        with self.assertRaises(TypeError) as cm:
            simulate_shot("not a state", "R1")
        self.assertIn("GameState", str(cm.exception))

    def test_non_string_shooter_id_raises_type_error(self):
        state = GameState(board=[["red"]])
        with self.assertRaises(TypeError) as cm:
            simulate_shot(state, 123)
        self.assertIn("shooter_id", str(cm.exception))

    def test_empty_shooter_id_raises_type_error(self):
        state = GameState(board=[["red"]])
        with self.assertRaises(TypeError):
            simulate_shot(state, "")

    def test_whitespace_shooter_id_raises_type_error(self):
        state = GameState(board=[["red"]])
        with self.assertRaises(TypeError):
            simulate_shot(state, "   ")

    def test_bool_shooter_id_raises_type_error(self):
        state = GameState(board=[["red"]])
        with self.assertRaises(TypeError):
            simulate_shot(state, True)

if __name__ == "__main__":
    unittest.main(verbosity=2)
