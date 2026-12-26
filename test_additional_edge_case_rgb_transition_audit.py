import copy
import math
import unittest

from rgb_transition_audit import audit_rgb
import main


def _minimal_observation(rgb_grid=None, image_size=(100, 80), grid_size=(2, 2), bounds=(0, 0, 100, 80)):
    if rgb_grid is None:
        rgb_grid = [
            [[10, 20, 30], [40, 50, 60]],
            [[70, 80, 90], [100, 110, 120]],
        ]
    return {
        "image_size": list(image_size),
        "grid_size": list(grid_size),
        "bounds": list(bounds),
        "raw_rgb": rgb_grid,
    }


class AdditionalRgbTransitionAuditEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid = _minimal_observation()
        self.valid_copy = copy.deepcopy(self.valid)

    def test_rejects_non_dict_previous_and_current(self):
        for bad in (None, [], "string", 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    audit_rgb(bad, self.valid)
                with self.assertRaises(TypeError):
                    audit_rgb(self.valid, bad)

    def test_rejects_non_numeric_or_bool_threshold(self):
        for bad in (None, "1", True, False, [], {}):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    audit_rgb(self.valid, self.valid, threshold=bad)

    def test_rejects_mismatched_image_size_grid_size_or_bounds(self):
        other = _minimal_observation(image_size=(99, 80))
        with self.assertRaisesRegex(ValueError, "dimensions"):
            audit_rgb(self.valid, other)

        other = _minimal_observation(grid_size=(3, 2))
        with self.assertRaisesRegex(ValueError, "Grid"):
            audit_rgb(self.valid, other)

        other = _minimal_observation(bounds=(1, 0, 100, 80))
        with self.assertRaisesRegex(ValueError, "calibration"):
            audit_rgb(self.valid, other)

    def test_rejects_missing_or_non_list_raw_rgb(self):
        for key in ("previous", "current"):
            data = copy.deepcopy(self.valid)
            del data["raw_rgb"]
            other = self.valid
            with self.subTest(missing=key):
                with self.assertRaisesRegex(ValueError, "Missing RGB"):
                    if key == "previous":
                        audit_rgb(data, other)
                    else:
                        audit_rgb(other, data)

            data = copy.deepcopy(self.valid)
            data["raw_rgb"] = "not-a-list"
            with self.subTest(non_list=key):
                with self.assertRaisesRegex(ValueError, "Missing RGB"):
                    if key == "previous":
                        audit_rgb(data, other)
                    else:
                        audit_rgb(other, data)

    def test_rejects_dimension_mismatch_and_ragged_grids(self):
        other = _minimal_observation(rgb_grid=[[[1, 2, 3]]])  # different rows
        with self.assertRaisesRegex(ValueError, "dimensions"):
            audit_rgb(self.valid, other)

        ragged = [
            [[1, 2, 3], [4, 5, 6]],
            [[7, 8, 9]],  # shorter
        ]
        data = _minimal_observation(rgb_grid=ragged)
        with self.assertRaisesRegex(ValueError, "rectangular"):
            audit_rgb(data, data)

    def test_rejects_invalid_rgb_samples(self):
        bad_samples = (
            None,
            [1, 2],
            [1, 2, 3, 4],
            [True, 2, 3],
            [1, False, 3],
            [1, 2, "3"],
            [float("nan"), 2, 3],
            [1, float("inf"), 3],
            [1, 2, -float("inf")],
        )
        for sample in bad_samples:
            grid = [
                [[10, 20, 30], [40, 50, 60]],
                [[70, 80, 90], sample],
            ]
            data = _minimal_observation(rgb_grid=grid)
            with self.subTest(sample=sample):
                with self.assertRaisesRegex(ValueError, "Invalid RGB"):
                    audit_rgb(data, data)

    def test_valid_synthetic_path_is_advisory_and_unmutated(self):
        result = audit_rgb(self.valid, self.valid)
        self.assertEqual(result["status"], "NO_SIGNIFICANT_RGB_CHANGE")
        self.assertFalse(result["visual_transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(self.valid, self.valid_copy)
        self.assertFalse(main.GAME_TAPS_ENABLED)

        # Interior change on a 3x3 grid (center cell)
        previous = _minimal_observation(
            rgb_grid=[
                [[10, 20, 30], [40, 50, 60], [1, 1, 1]],
                [[70, 80, 90], [100, 110, 120], [2, 2, 2]],
                [[3, 3, 3], [4, 4, 4], [5, 5, 5]],
            ],
            grid_size=(3, 3),
            image_size=(150, 120),
            bounds=(0, 0, 150, 120),
        )
        changed = copy.deepcopy(previous)
        changed["raw_rgb"][1][1] = [200, 200, 200]
        result = audit_rgb(previous, changed)
        self.assertEqual(result["status"], "INTERIOR_RGB_CHANGES_DETECTED")
        self.assertFalse(result["visual_transition_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertEqual(previous, _minimal_observation(
            rgb_grid=[
                [[10, 20, 30], [40, 50, 60], [1, 1, 1]],
                [[70, 80, 90], [100, 110, 120], [2, 2, 2]],
                [[3, 3, 3], [4, 4, 4], [5, 5, 5]],
            ],
            grid_size=(3, 3),
            image_size=(150, 120),
            bounds=(0, 0, 150, 120),
        ))


if __name__ == "__main__":
    unittest.main()
