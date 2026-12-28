import unittest

from observation_pipeline import evaluate_observations


def observation(board, image_size=(1080, 2220),
                grid_size=(35, 35), bounds=(201, 431, 881, 1113)):
    return {
        "board": board,
        "image_size": list(image_size),
        "grid_size": list(grid_size),
        "bounds": list(bounds),
    }


class ObservationPipelineTests(unittest.TestCase):
    def setUp(self):
        self.board = [["white"] * 5 for _ in range(5)]

    def test_unchanged_board(self):
        result = evaluate_observations(
            observation(self.board),
            observation([row[:] for row in self.board]),
        )
        self.assertEqual(result["status"], "NO_BOARD_CHANGE")

    def test_uniform_edge_changes_rejected(self):
        changed = [row[:] for row in self.board]
        changed[0] = ["green"] * 5
        result = evaluate_observations(
            observation(self.board), observation(changed)
        )
        self.assertEqual(
            result["status"], "REJECTED_SUSPICIOUS_EDGE_CHANGE"
        )

    def test_interior_changes_need_review(self):
        changed = [row[:] for row in self.board]
        changed[2][2] = "green"
        result = evaluate_observations(
            observation(self.board), observation(changed)
        )
        self.assertEqual(
            result["status"], "INTERIOR_CHANGE_NEEDS_REVIEW"
        )

    def test_single_edge_change_needs_review(self):
        changed = [row[:] for row in self.board]
        changed[0][0] = "green"
        result = evaluate_observations(
            observation(self.board), observation(changed)
        )
        self.assertEqual(result["status"], "EDGE_CHANGE_NEEDS_REVIEW")

    def test_different_image_size_rejected(self):
        result = evaluate_observations(
            observation(self.board),
            observation(self.board, image_size=(720, 1280)),
        )
        self.assertEqual(
            result["status"], "REJECTED_INCOMPATIBLE_OBSERVATIONS"
        )

    def test_different_grid_rejected(self):
        result = evaluate_observations(
            observation(self.board),
            observation(self.board, grid_size=(34, 35)),
        )
        self.assertEqual(
            result["status"], "REJECTED_INCOMPATIBLE_OBSERVATIONS"
        )

    def test_tile_removals_never_claimed_verified(self):
        changed = [row[:] for row in self.board]
        changed[2][2] = "green"
        result = evaluate_observations(
            observation(self.board), observation(changed)
        )
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])

    def test_incompatible_observation_keeps_safety_flags_false(self):
        result = evaluate_observations(
            observation(self.board),
            observation(self.board, image_size=(720, 1280)),
        )
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])


    def test_non_dict_previous_raises_type_error(self):
        with self.assertRaises(TypeError):
            evaluate_observations(None, observation(self.board))

    def test_non_dict_current_raises_type_error(self):
        with self.assertRaises(TypeError):
            evaluate_observations(observation(self.board), "not-a-dict")

    def test_non_dict_both_raises_type_error(self):
        with self.assertRaises(TypeError):
            evaluate_observations([], [])

    def test_missing_board_key_rejected(self):
        prev = observation(self.board)
        del prev["board"]
        result = evaluate_observations(prev, observation(self.board))
        self.assertEqual(result["status"], "REJECTED_INCOMPATIBLE_OBSERVATIONS")
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])

    def test_empty_board_rejected(self):
        result = evaluate_observations(
            observation([]),
            observation(self.board),
        )
        self.assertEqual(result["status"], "REJECTED_INCOMPATIBLE_OBSERVATIONS")
        self.assertIn("Empty board data", result["errors"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])

    def test_invalid_cell_type_returns_rejected_invalid_board(self):
        bad = [row[:] for row in self.board]
        bad[1][1] = 42  # not None or str
        result = evaluate_observations(
            observation(self.board),
            observation(bad),
        )
        self.assertEqual(result["status"], "REJECTED_INVALID_BOARD")
        self.assertTrue(any("Invalid cell type" in e for e in result["errors"]))
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])

    def test_mismatched_row_counts_rejected_invalid_board(self):
        shorter = [row[:] for row in self.board[:4]]
        result = evaluate_observations(
            observation(self.board),
            observation(shorter),
        )
        self.assertEqual(result["status"], "REJECTED_INVALID_BOARD")
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])

    def test_inputs_not_mutated_on_valid_path(self):
        prev = observation(self.board)
        curr = observation([row[:] for row in self.board])
        prev_board_orig = [row[:] for row in prev["board"]]
        curr_board_orig = [row[:] for row in curr["board"]]
        evaluate_observations(prev, curr)
        self.assertEqual(prev["board"], prev_board_orig)
        self.assertEqual(curr["board"], curr_board_orig)

    def test_inputs_not_mutated_on_invalid_path(self):
        prev = observation(self.board)
        curr = observation(self.board)
        curr["board"] = [row[:] for row in self.board]
        curr["board"][0][0] = True  # invalid
        prev_orig_cell = prev["board"][0][0]
        evaluate_observations(prev, curr)
        self.assertEqual(prev["board"][0][0], prev_orig_cell)


if __name__ == "__main__":
    unittest.main(verbosity=2)
