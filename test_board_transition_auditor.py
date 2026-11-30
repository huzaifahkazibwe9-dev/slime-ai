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

    def test_wrong_row_count_rejected(self):
        result = audit_transition(
            [["cyan"]], [["cyan"], ["white"]]
        )
        self.assertFalse(result["valid"])

    def test_non_rectangular_board_rejected(self):
        result = audit_transition(
            [["cyan", "white"]], [["cyan"], ["white"]]
        )
        self.assertFalse(result["valid"])

    def test_multiple_removals_counted(self):
        result = audit_transition(
            [["cyan", "white"], ["blue", "red"]],
            [[None, "white"], [None, None]]
        )
        self.assertTrue(result["valid"])
        self.assertEqual(result["removed"], 3)
        self.assertEqual(result["after_occupied"], 1)

    def test_boolean_cell_rejected(self):
        result = audit_transition([[True]], [[None]])
        self.assertFalse(result["valid"])
        self.assertTrue(any("Invalid cell value" in e for e in result["errors"]))

    def test_empty_string_cell_rejected(self):
        result = audit_transition([[""]], [[None]])
        self.assertFalse(result["valid"])
        self.assertTrue(any("Invalid cell value" in e for e in result["errors"]))

    def test_whitespace_only_cell_rejected(self):
        result = audit_transition([["   "]], [["white"]])
        self.assertFalse(result["valid"])
        self.assertTrue(any("Invalid cell value" in e for e in result["errors"]))

    def test_non_string_cell_rejected(self):
        result = audit_transition([[1]], [[None]])
        self.assertFalse(result["valid"])
        self.assertTrue(any("Invalid cell value" in e for e in result["errors"]))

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

    def test_invalid_in_after_board_rejected(self):
        result = audit_transition([["cyan"]], [[False]])
        self.assertFalse(result["valid"])
        self.assertTrue(any("after" in e for e in result["errors"]))



    def test_non_list_before_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition(None, [["cyan"]])

    def test_non_list_after_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition([["cyan"]], "not a board")

    def test_non_list_both_raises_type_error(self):
        with self.assertRaises(TypeError):
            audit_transition({}, 42)


if __name__ == "__main__":
    unittest.main(verbosity=2)

