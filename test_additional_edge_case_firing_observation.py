import unittest

from firing_observation import validate_observation


class AdditionalFiringObservationEdgeCases(unittest.TestCase):
    def test_empty_position_id_raises_type_error(self):
        with self.assertRaises(TypeError):
            validate_observation("", "up", [10, 20], 40, 39, True)

    def test_whitespace_position_id_raises_type_error(self):
        with self.assertRaises(TypeError):
            validate_observation("   ", "up", [10, 20], 40, 39, True)

    def test_non_string_direction_raises_type_error(self):
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", 123, [10, 20], 40, 39, True)

    def test_non_bool_directly_observed_raises_type_error(self):
        for bad in (None, 1, "yes", [], {}):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    validate_observation("bottom_1", "up", [10, 20], 40, 39, bad)

    def test_non_sequence_cell_raises_type_error(self):
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", "up", "not-a-cell", 40, 39, True)

    def test_bool_ammo_raises_type_error(self):
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", "up", [10, 20], True, 39, True)
        with self.assertRaises(TypeError):
            validate_observation("bottom_1", "up", [10, 20], 40, False, True)

    def test_wrong_length_cell_returns_false(self):
        ok, msg = validate_observation("bottom_1", "up", [10], 40, 39, True)
        self.assertFalse(ok)
        self.assertIn("must be [x, y]", msg)

    def test_ammo_not_decreasing_returns_false(self):
        ok, msg = validate_observation("bottom_1", "up", [10, 20], 10, 10, True)
        self.assertFalse(ok)
        self.assertIn("decrease", msg.lower())

    def test_remains_advisory_no_side_effects(self):
        # Confirm the function is pure and does not claim verification beyond geometry.
        ok, msg = validate_observation("bottom_1", "up", [10, 20], 40, 39, True)
        self.assertTrue(ok)
        self.assertIn("consistent", msg.lower())
        # No mutation or external claims possible in this pure function.


if __name__ == "__main__":
    unittest.main()
