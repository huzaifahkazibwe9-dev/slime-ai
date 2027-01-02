import unittest
from board_transition_auditor import audit_transition


class BoardTransitionTests(unittest.TestCase):

    def test_removed_tile(self):
        result = audit_transition(
            [["cyan", "white"]], [[None, "white"]]
        )
        self.assertTrue(result["valid"])
        self.assertEqual(result["removed"], 1)

    def test_unchanged_board(self):
        board = [["cyan", "white"]]
        result = audit_transition(board, board)
        self.assertTrue(result["valid"])
        self.assertEqual(result["unchanged"], 2)

    def test_new_tile_rejected(self):
        result = audit_transition(
            [[None, "white"]], [["cyan", "white"]]
        )
        self.assertFalse(result["valid"])
        self.assertEqual(result["added"], 1)

    def test_recolouring_rejected(self):
        result = audit_transition([["cyan"]], [["blue"]])
        self.assertFalse(result["valid"])
        self.assertEqual(result["recoloured"], 1)

    def test_wrong_row_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            audit_transition(
                [["cyan"]], [["cyan"], ["white"]]
            )

    def test_non_rectangular_board_raises_value_error(self):
        with self.assertRaises(ValueError):
            audit_transition(
                [["cyan", "white"]], [["cyan"], ["white"]]
            )

    def test_multiple_removals_counted(self):
        result = audit_transition(
            [["cyan", "white"], ["blue", "red"]],
            [[None, "white"], [None, None]]
        )
        self.assertTrue(result["valid"])
        self.assertEqual(result["removed"], 3)
        self.assertEqual(result["after_occupied"], 1)

    def test_boolean_cell_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition([[True]], [[None]])

    def test_empty_string_cell_raises_value_error(self):
        with self.assertRaises(ValueError):
            audit_transition([[""]], [[None]])

    def test_whitespace_only_cell_raises_value_error(self):
        with self.assertRaises(ValueError):
            audit_transition([["   "]], [["white"]])

    def test_non_string_cell_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition([[1]], [[None]])

    def test_none_remains_valid_empty_marker(self):
        result = audit_transition([[None, "cyan"]], [[None, None]])
        self.assertTrue(result["valid"])
        self.assertEqual(result["removed"], 1)
        self.assertEqual(result["unchanged"], 1)

    def test_internal_whitespace_label_preserved(self):
        # Labels containing non-whitespace characters are accepted
        result = audit_transition([["light blue"]], [["light blue"]])
        self.assertTrue(result["valid"])
        self.assertEqual(result["unchanged"], 1)

    def test_invalid_in_after_board_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition([["cyan"]], [[False]])

    def test_non_list_before_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition(None, [["cyan"]])

    def test_non_list_after_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition([["cyan"]], "not a board")

    def test_non_list_both_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition({}, 42)

    def test_non_list_row_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition([["cyan"]], ["not-a-list"])

    def test_empty_board_raises_value_error(self):
        with self.assertRaises(ValueError):
            audit_transition([], [])


    def test_audit_transition_never_claims_gameplay_or_enables_taps(self):
        """Synthetic offline safety check: transition reports stay advisory."""
        # Valid removal
        valid = audit_transition([["red", "blue"]], [[None, "blue"]])
        self.assertTrue(valid["valid"])
        self.assertNotEqual(valid.get("game_taps_enabled"), True)
        self.assertNotEqual(valid.get("gameplay_verified"), True)
        self.assertNotEqual(valid.get("pixel_removal_verified"), True)

        # Invalid (recolour)
        invalid = audit_transition([["red"]], [["blue"]])
        self.assertFalse(invalid["valid"])
        self.assertNotEqual(invalid.get("game_taps_enabled"), True)
        self.assertNotEqual(invalid.get("gameplay_verified"), True)

        # No mutation of inputs
        before = [["cyan"]]
        after = [[None]]
        audit_transition(before, after)
        self.assertEqual(before, [["cyan"]])
        self.assertEqual(after, [[None]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
