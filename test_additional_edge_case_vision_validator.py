import math
import unittest

from vision_validator import classify_rgb, audit_data


class AdditionalVisionValidatorEdgeCases(unittest.TestCase):
    def test_classify_rgb_rejects_non_sequence(self):
        for bad in (None, 255, "red", {"r": 255}, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    classify_rgb(bad)

    def test_classify_rgb_rejects_wrong_length(self):
        for bad in ([], [255], [255, 0], [255, 0, 0, 0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    classify_rgb(bad)

    def test_classify_rgb_rejects_bool_channels(self):
        with self.assertRaises(TypeError):
            classify_rgb([True, 0, 0])
        with self.assertRaises(TypeError):
            classify_rgb([0, False, 0])
        with self.assertRaises(TypeError):
            classify_rgb([0, 0, True])

    def test_classify_rgb_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            classify_rgb([float("nan"), 0, 0])
        with self.assertRaises(ValueError):
            classify_rgb([0, float("inf"), 0])
        with self.assertRaises(ValueError):
            classify_rgb([0, 0, float("-inf")])

    def test_classify_rgb_rejects_non_numeric(self):
        with self.assertRaises(TypeError):
            classify_rgb(["255", 0, 0])
        with self.assertRaises(TypeError):
            classify_rgb([None, 0, 0])

    def test_audit_data_rejects_non_dict(self):
        for bad in (None, [], "data", 42, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    audit_data(bad)

    def test_audit_data_invalid_grid_size_fail_closed(self):
        for bad in (None, [], [1], [1, 2, 3], [True, 2], [0, 2], [-1, 5], [1.5, 2]):
            with self.subTest(bad=bad):
                result = audit_data({"grid_size": bad, "board": [], "raw_rgb": []})
                self.assertFalse(result["passed"])
                self.assertIn("Invalid grid_size", result["errors"])

    def test_remains_advisory_safety_flags_false(self):
        data = {
            "grid_size": [1, 1],
            "board": [["red"]],
            "raw_rgb": [[[255, 0, 0]]],
            "counts": {"red": 1},
            "occupancy": {"initial_occupancy_user_confirmed": False},
        }
        result = audit_data(data)
        self.assertTrue(result.get("passed"))
        self.assertFalse(result.get("vision_classification_verified"))
        self.assertFalse(result.get("gameplay_colour_mapping_verified"))
        self.assertFalse(result.get("gameplay_taps_enabled"))
        # Pure function: no mutation of input
        self.assertEqual(data["board"][0][0], "red")


if __name__ == "__main__":
    unittest.main()
