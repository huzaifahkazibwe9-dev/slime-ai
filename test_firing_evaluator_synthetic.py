import unittest
import copy

from game_state import GameState
from firing_evaluator import trace_firing_path, evaluate_firing_target


class FiringEvaluatorSyntheticTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", None, "blue"],
            [None, "green", None],
            ["blue", None, "red"],
        ]
        self.state = GameState(board=copy.deepcopy(self.board))

    def test_valid_trace_does_not_mutate_state(self):
        original = copy.deepcopy(self.state.board)
        result = trace_firing_path(self.state, (0, 0), "right")
        self.assertTrue(result["found"])
        self.assertEqual(result["colour"], "red")
        self.assertEqual(self.state.board, original)

    def test_valid_evaluate_advisory_only(self):
        original = copy.deepcopy(self.state.board)
        result = evaluate_firing_target(
            self.state, (0, 0), "right", shooter_colour="red"
        )
        self.assertEqual(result["status"], "MATCH")
        self.assertTrue(result["colour_match"])
        self.assertEqual(self.state.board, original)

    def test_none_shooter_colour_is_advisory(self):
        result = evaluate_firing_target(self.state, (0, 0), "right")
        self.assertEqual(result["status"], "TARGET_FOUND_COLOUR_UNVERIFIED")
        self.assertIsNone(result["colour_match"])

    def test_no_target_path(self):
        empty = GameState(board=[[None, None], [None, None]])
        result = evaluate_firing_target(empty, (0, 0), "right", "red")
        self.assertFalse(result["found"])
        self.assertEqual(result["status"], "NO_TARGET")
        self.assertIsNone(result["colour_match"])

    def test_rejects_non_gamestate(self):
        bad = [None, "not-state", {"board": []}, 42, True]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    trace_firing_path(value, (0, 0), "right")
                with self.assertRaises(TypeError):
                    evaluate_firing_target(value, (0, 0), "right")

    def test_rejects_bad_entry_cell(self):
        bad_cells = [
            None,
            "00",
            (0,),
            (0, 0, 0),
            (True, 0),
            (0, False),
            (1.5, 0),
            (0, "1"),
            [],
            [0],
        ]
        for cell in bad_cells:
            with self.subTest(cell=cell):
                with self.assertRaises(TypeError):
                    trace_firing_path(self.state, cell, "right")
                with self.assertRaises(TypeError):
                    evaluate_firing_target(self.state, cell, "right")

    def test_rejects_unsupported_direction(self):
        for direction in ["diagonal", "", "UP", 1, None, True]:
            with self.subTest(direction=direction):
                with self.assertRaises(ValueError):
                    trace_firing_path(self.state, (0, 0), direction)
                with self.assertRaises(ValueError):
                    evaluate_firing_target(self.state, (0, 0), direction)

    def test_rejects_bad_shooter_colour(self):
        bad_colours = [True, False, "", "   ", 42, 1.5, [], {}]
        for colour in bad_colours:
            with self.subTest(colour=colour):
                with self.assertRaises(TypeError):
                    evaluate_firing_target(
                        self.state, (0, 0), "right", shooter_colour=colour
                    )

    def test_accepts_integer_entry_and_none_colour(self):
        result = evaluate_firing_target(self.state, [1, 1], "up", None)
        self.assertTrue(result["found"])
        self.assertEqual(result["status"], "TARGET_FOUND_COLOUR_UNVERIFIED")


if __name__ == "__main__":
    unittest.main()
