import unittest
import math

from color_matcher import rgb_distance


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


from color_matcher import build_color_match_report


def _minimal_board(rows=2, cols=2, fill=(10, 20, 30)):
    """Synthetic rectangular RGB grid (in-memory only)."""
    return {
        "raw_rgb": [[list(fill) for _ in range(cols)] for _ in range(rows)]
    }


def _minimal_shooter(sid="s1", name="red", rgb=(10, 20, 30), ammo=5):
    return {
        "id": sid,
        "color": {"name": name, "rgb": list(rgb)},
        "ammo": ammo,
    }


class BuildColorMatchReportTests(unittest.TestCase):
    def test_valid_synthetic_report_structure(self):
        board = _minimal_board()
        shooters = {"visible_shooters": [_minimal_shooter()]}
        report = build_color_match_report(board, shooters, threshold=10.0)
        self.assertEqual(report["board_dimensions"], [2, 2])
        self.assertEqual(report["matching_method"], "RGB Euclidean distance")
        self.assertEqual(report["threshold"], 10.0)
        self.assertEqual(len(report["results"]), 1)
        self.assertFalse(report["confirmed_targets"])
        self.assertFalse(report["gameplay_colour_mapping_verified"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertIn("Advisory only", report["warning"])
        r0 = report["results"][0]
        self.assertEqual(r0["shooter_id"], "s1")
        self.assertEqual(r0["color"], "red")
        self.assertEqual(r0["ammo"], 5)
        self.assertFalse(r0["confirmed_targets"])
        self.assertEqual(r0["matching_cells"], 4)  # all cells identical
        self.assertEqual(r0["nearest_distance"], 0.0)

    def test_safety_flags_always_false_on_valid_input(self):
        board = _minimal_board(3, 3, fill=(100, 50, 25))
        shooters = {
            "visible_shooters": [
                _minimal_shooter("a", "blue", (100, 50, 25), 0),
                _minimal_shooter("b", "green", (0, 255, 0), 3),
            ]
        }
        report = build_color_match_report(board, shooters)
        self.assertFalse(report["confirmed_targets"])
        self.assertFalse(report["gameplay_colour_mapping_verified"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        for r in report["results"]:
            self.assertFalse(r["confirmed_targets"])

    def test_rejects_non_dict_board(self):
        for bad in (None, [], "x", 1, True):
            with self.assertRaises(TypeError):
                build_color_match_report(bad, {"visible_shooters": []})

    def test_rejects_non_dict_shooter_data(self):
        board = _minimal_board()
        for bad in (None, [], "x", 1):
            with self.assertRaises(TypeError):
                build_color_match_report(board, bad)

    def test_rejects_invalid_threshold(self):
        board = _minimal_board()
        shooters = {"visible_shooters": []}
        for bad in (True, -1, float("nan"), float("inf"), "10"):
            with self.assertRaises(ValueError):
                build_color_match_report(board, shooters, threshold=bad)

    def test_rejects_missing_or_empty_raw_rgb(self):
        shooters = {"visible_shooters": []}
        with self.assertRaises(ValueError):
            build_color_match_report({}, shooters)
        with self.assertRaises(ValueError):
            build_color_match_report({"raw_rgb": []}, shooters)

    def test_rejects_non_rectangular_raw_rgb(self):
        shooters = {"visible_shooters": []}
        with self.assertRaises(ValueError):
            build_color_match_report(
                {"raw_rgb": [[[1, 2, 3]], [[1, 2, 3], [4, 5, 6]]]},
                shooters,
            )

    def test_rejects_invalid_rgb_sample(self):
        shooters = {"visible_shooters": []}
        bad_board = {"raw_rgb": [[[1, 2, "x"]]]}
        with self.assertRaises(ValueError):
            build_color_match_report(bad_board, shooters)
        bad_board2 = {"raw_rgb": [[[1, 2, float("nan")]]]}
        with self.assertRaises(ValueError):
            build_color_match_report(bad_board2, shooters)

    def test_rejects_missing_visible_shooters(self):
        board = _minimal_board()
        with self.assertRaises(TypeError):
            build_color_match_report(board, {})
        with self.assertRaises(TypeError):
            build_color_match_report(board, {"visible_shooters": "not-list"})

    def test_rejects_invalid_shooter_entries(self):
        board = _minimal_board()
        with self.assertRaises(TypeError):
            build_color_match_report(
                board, {"visible_shooters": ["not-a-dict"]}
            )
        with self.assertRaises(TypeError):
            build_color_match_report(
                board, {"visible_shooters": [{"color": "red"}]}
            )
        with self.assertRaises(ValueError):
            build_color_match_report(
                board,
                {
                    "visible_shooters": [
                        {
                            "id": "s1",
                            "color": {"name": "red", "rgb": [1, 2]},
                            "ammo": 1,
                        }
                    ]
                },
            )
        with self.assertRaises(ValueError):
            build_color_match_report(
                board,
                {
                    "visible_shooters": [
                        {
                            "id": "s1",
                            "color": {"name": "", "rgb": [1, 2, 3]},
                            "ammo": 1,
                        }
                    ]
                },
            )
        with self.assertRaises(ValueError):
            build_color_match_report(
                board,
                {
                    "visible_shooters": [
                        {
                            "id": "",
                            "color": {"name": "red", "rgb": [1, 2, 3]},
                            "ammo": 1,
                        }
                    ]
                },
            )
        with self.assertRaises(ValueError):
            build_color_match_report(
                board,
                {
                    "visible_shooters": [
                        {
                            "id": "s1",
                            "color": {"name": "red", "rgb": [1, 2, 3]},
                            "ammo": -1,
                        }
                    ]
                },
            )
        with self.assertRaises(ValueError):
            build_color_match_report(
                board,
                {
                    "visible_shooters": [
                        {
                            "id": "s1",
                            "color": {"name": "red", "rgb": [1, 2, 3]},
                            "ammo": True,
                        }
                    ]
                },
            )

    def test_zero_ammo_accepted(self):
        board = _minimal_board()
        shooters = {
            "visible_shooters": [_minimal_shooter(ammo=0)]
        }
        report = build_color_match_report(board, shooters)
        self.assertEqual(report["results"][0]["ammo"], 0)
        self.assertFalse(report["confirmed_targets"])

    def test_empty_visible_shooters_produces_empty_results(self):
        board = _minimal_board()
        report = build_color_match_report(
            board, {"visible_shooters": []}
        )
        self.assertEqual(report["results"], [])
        self.assertFalse(report["confirmed_targets"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
