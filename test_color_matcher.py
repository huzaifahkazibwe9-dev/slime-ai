import copy
import math
import unittest

from color_matcher import build_color_match_report, rgb_distance






class RgbDistanceTests(unittest.TestCase):
    def test_identical_vectors_return_zero(self):
        self.assertEqual(rgb_distance([10, 20, 30], [10, 20, 30]), 0.0)

    def test_known_euclidean_distance(self):
        # Distance between (0,0,0) and (3,4,0) is 5
        self.assertAlmostEqual(rgb_distance([0, 0, 0], [3, 4, 0]), 5.0)
        self.assertAlmostEqual(rgb_distance([255, 0, 0], [0, 0, 0]), 255.0)

    def test_accepts_tuples_and_lists(self):
        self.assertEqual(rgb_distance((1, 2, 3), [1, 2, 3]), 0.0)

    def test_rejects_wrong_length(self):
        with self.assertRaises(ValueError):
            rgb_distance([1, 2], [1, 2, 3])
        with self.assertRaises(ValueError):
            rgb_distance([1, 2, 3, 4], [1, 2, 3])

    def test_rejects_non_sequence(self):
        with self.assertRaises(TypeError):
            rgb_distance("abc", [1, 2, 3])
        with self.assertRaises(TypeError):
            rgb_distance(None, [1, 2, 3])

    def test_rejects_boolean_channels(self):
        with self.assertRaises(TypeError):
            rgb_distance([True, 0, 0], [0, 0, 0])
        with self.assertRaises(TypeError):
            rgb_distance([1, False, 0], [1, 0, 0])

    def test_rejects_non_numeric(self):
        with self.assertRaises(TypeError):
            rgb_distance(["a", 0, 0], [0, 0, 0])
        with self.assertRaises(TypeError):
            rgb_distance([1, None, 0], [1, 0, 0])

    def test_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            rgb_distance([float("nan"), 0, 0], [0, 0, 0])
        with self.assertRaises(ValueError):
            rgb_distance([0, float("inf"), 0], [0, 0, 0])
        with self.assertRaises(ValueError):
            rgb_distance([0, 0, float("-inf")], [0, 0, 0])


if __name__ == "__main__":
    unittest.main()


class BuildColorMatchReportTests(unittest.TestCase):
    def _minimal_board(self):
        return {
            "raw_rgb": [
                [[10, 20, 30], [40, 50, 60]],
                [[70, 80, 90], [100, 110, 120]],
            ]
        }

    def _minimal_shooter(self):
        return {
            "visible_shooters": [
                {
                    "id": "s1",
                    "color": {"name": "red", "rgb": [15, 25, 35]},
                    "ammo": 3,
                }
            ]
        }

    def test_valid_synthetic_report_is_advisory(self):
        report = build_color_match_report(self._minimal_board(), self._minimal_shooter())
        self.assertFalse(report["confirmed_targets"])
        self.assertFalse(report["gameplay_colour_mapping_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(report["board_dimensions"], [2, 2])
        self.assertEqual(len(report["results"]), 1)
        self.assertFalse(report["results"][0]["confirmed_targets"])
        self.assertEqual(report["results"][0]["shooter_id"], "s1")

    def test_rejects_non_dict_board(self):
        with self.assertRaises(TypeError):
            build_color_match_report("not a dict", self._minimal_shooter())

    def test_rejects_non_dict_shooter_data(self):
        with self.assertRaises(TypeError):
            build_color_match_report(self._minimal_board(), None)

    def test_rejects_invalid_threshold(self):
        board = self._minimal_board()
        shooters = self._minimal_shooter()
        with self.assertRaises(ValueError):
            build_color_match_report(board, shooters, threshold=-1)
        with self.assertRaises(ValueError):
            build_color_match_report(board, shooters, threshold=True)
        with self.assertRaises(ValueError):
            build_color_match_report(board, shooters, threshold=float("nan"))

    def test_rejects_empty_raw_rgb(self):
        board = {"raw_rgb": []}
        with self.assertRaises(ValueError):
            build_color_match_report(board, self._minimal_shooter())

    def test_rejects_non_rectangular_raw_rgb(self):
        board = {"raw_rgb": [[[1, 2, 3]], [[1, 2, 3], [4, 5, 6]]]}
        with self.assertRaises(ValueError):
            build_color_match_report(board, self._minimal_shooter())

    def test_rejects_invalid_rgb_sample(self):
        board = {"raw_rgb": [[[1, 2, 3], [True, 0, 0]]]}
        with self.assertRaises(ValueError):
            build_color_match_report(board, self._minimal_shooter())

    def test_rejects_missing_visible_shooters(self):
        with self.assertRaises(TypeError):
            build_color_match_report(self._minimal_board(), {})

    def test_rejects_invalid_shooter_structure(self):
        shooters = {"visible_shooters": ["not a dict"]}
        with self.assertRaises(TypeError):
            build_color_match_report(self._minimal_board(), shooters)

    def test_rejects_invalid_ammo(self):
        shooters = self._minimal_shooter()
        shooters["visible_shooters"][0]["ammo"] = -1
        with self.assertRaises(ValueError):
            build_color_match_report(self._minimal_board(), shooters)
        shooters["visible_shooters"][0]["ammo"] = True
        with self.assertRaises(ValueError):
            build_color_match_report(self._minimal_board(), shooters)

    def test_does_not_mutate_inputs(self):
        board = self._minimal_board()
        shooters = self._minimal_shooter()
        board_copy = copy.deepcopy(board)
        shooters_copy = copy.deepcopy(shooters)
        build_color_match_report(board, shooters)
        self.assertEqual(board, board_copy)
        self.assertEqual(shooters, shooters_copy)


if __name__ == "__main__":
    unittest.main()
