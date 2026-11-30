import unittest
from edge_change_guard import inspect_edge_changes


class EdgeChangeGuardTests(unittest.TestCase):
    def setUp(self):
        self.old = [["white"] * 5 for _ in range(5)]

    def test_unchanged_board(self):
        result = inspect_edge_changes(self.old, self.old)
        self.assertEqual(result["status"], "UNCHANGED")
        self.assertEqual(result["changed_cells"], 0)

    def test_uniform_edge_changes_flagged(self):
        new = [row[:] for row in self.old]
        new[4][0] = "green"
        new[4][1] = "green"
        new[4][2] = "green"

        result = inspect_edge_changes(self.old, new)
        self.assertEqual(
            result["status"], "SUSPICIOUS_EDGE_ONLY_CHANGE"
        )
        self.assertEqual(result["edge_changes"], 3)
        self.assertEqual(result["interior_changes"], 0)

    def test_interior_change_not_misclassified_as_overlay(self):
        new = [row[:] for row in self.old]
        new[2][2] = "green"

        result = inspect_edge_changes(self.old, new)
        self.assertEqual(
            result["status"], "INTERIOR_CHANGE_REQUIRES_VALIDATION"
        )

    def test_mixed_edge_replacements_not_uniform(self):
        new = [row[:] for row in self.old]
        new[4][0] = "green"
        new[4][1] = "blue"
        new[4][2] = "green"

        result = inspect_edge_changes(self.old, new)
        self.assertFalse(result["uniform_edge_replacement"])
        self.assertNotEqual(
            result["status"], "SUSPICIOUS_EDGE_ONLY_CHANGE"
        )

    def test_safety_flags_always_disabled(self):
        result = inspect_edge_changes(self.old, self.old)
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["game_taps_enabled"])

    def test_rejects_non_rectangular_board(self):
        with self.assertRaises(ValueError):
            inspect_edge_changes(
                [["white", "white"], ["white"]],
                [["white", "white"], ["white"]],
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)


class EdgeChangeGuardAdditionalTests(unittest.TestCase):
    def test_empty_board_raises(self):
        with self.assertRaises(ValueError):
            inspect_edge_changes([], [])

    def test_different_row_counts_raise(self):
        old = [["white"] * 3 for _ in range(3)]
        new = [["white"] * 3 for _ in range(2)]
        with self.assertRaises(ValueError):
            inspect_edge_changes(old, new)

    def test_empty_rows_raise(self):
        with self.assertRaises(ValueError):
            inspect_edge_changes([[]], [[]])

    def test_single_edge_change_requires_validation(self):
        old = [["white"] * 4 for _ in range(4)]
        new = [row[:] for row in old]
        new[0][1] = "green"
        result = inspect_edge_changes(old, new)
        self.assertEqual(result["status"], "EDGE_CHANGE_REQUIRES_VALIDATION")
        self.assertEqual(result["edge_changes"], 1)
        self.assertEqual(result["interior_changes"], 0)
        self.assertTrue(result["uniform_edge_replacement"])

    def test_one_by_one_unchanged(self):
        result = inspect_edge_changes([["white"]], [["white"]])
        self.assertEqual(result["status"], "UNCHANGED")

    def test_one_by_one_change_is_edge(self):
        result = inspect_edge_changes([["white"]], [["green"]])
        self.assertEqual(result["status"], "EDGE_CHANGE_REQUIRES_VALIDATION")
        self.assertEqual(result["edge_changes"], 1)
        self.assertEqual(result["interior_changes"], 0)

    def test_none_values_are_compared_directly(self):
        old = [[None, "white", "white"], ["white", "white", "white"], ["white", "white", "white"]]
        new = [[None, "white", "white"], ["white", "green", "white"], ["white", "white", "white"]]
        result = inspect_edge_changes(old, new)
        self.assertEqual(result["changed_cells"], 1)
        self.assertEqual(result["status"], "INTERIOR_CHANGE_REQUIRES_VALIDATION")

    def test_replacement_counts_recorded(self):
        old = [["white"] * 5 for _ in range(5)]
        new = [row[:] for row in old]
        new[0][0] = "green"
        new[0][1] = "blue"
        new[4][4] = "green"
        result = inspect_edge_changes(old, new)
        self.assertEqual(result["replacement_counts"], {"green": 2, "blue": 1})
        self.assertFalse(result["uniform_edge_replacement"])

    def test_rejects_non_string_colour(self):
        old = [["white", "white"], ["white", "white"]]
        new = [["white", 1], ["white", "white"]]
        with self.assertRaises(ValueError):
            inspect_edge_changes(old, new)

    def test_rejects_boolean_colour(self):
        old = [["white", "white"], ["white", "white"]]
        new = [["white", True], ["white", "white"]]
        with self.assertRaises(ValueError):
            inspect_edge_changes(old, new)

    def test_rejects_empty_string_colour(self):
        old = [["white", "white"], ["white", "white"]]
        new = [["white", ""], ["white", "white"]]
        with self.assertRaises(ValueError):
            inspect_edge_changes(old, new)

    def test_rejects_whitespace_only_colour(self):
        old = [["white", "white"], ["white", "white"]]
        new = [["white", "   "], ["white", "white"]]
        with self.assertRaises(ValueError):
            inspect_edge_changes(old, new)

    def test_allows_none_as_empty_cell(self):
        # Existing None comparison behaviour is preserved
        old = [[None, "white"], ["white", "white"]]
        new = [[None, "green"], ["white", "white"]]
        result = inspect_edge_changes(old, new)
        self.assertEqual(result["changed_cells"], 1)
        self.assertEqual(result["edge_changes"], 1)


class EdgeChangeGuardTypeTests(unittest.TestCase):
    def test_rejects_non_list_previous(self):
        with self.assertRaises(TypeError):
            inspect_edge_changes(None, [["white"]])

    def test_rejects_non_list_current(self):
        with self.assertRaises(TypeError):
            inspect_edge_changes([["white"]], None)

    def test_rejects_string_as_board(self):
        with self.assertRaises(TypeError):
            inspect_edge_changes("white", [["white"]])

    def test_rejects_dict_as_board(self):
        with self.assertRaises(TypeError):
            inspect_edge_changes({"board": [["white"]]}, [["white"]])
