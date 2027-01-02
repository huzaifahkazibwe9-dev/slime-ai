import unittest
import copy
from persistent_transition import persistent_transition


def make_obs(rgb=None, grid=(3, 3), image=(100, 100), bounds=(0, 0, 100, 100)):
    if rgb is None:
        rgb = [[[0, 0, 0] for _ in range(grid[1])] for _ in range(grid[0])]
    return {
        "raw_rgb": rgb,
        "grid_size": list(grid),
        "image_size": list(image),
        "bounds": list(bounds),
    }


class PersistentTransitionAdditionalEdgeCases(unittest.TestCase):
    def test_fail_closed_on_non_dict_any_observation(self):
        valid = make_obs()
        for bad in (None, [], "str", 42, True, 3.14, b"bytes"):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    persistent_transition(bad, valid, valid)
                with self.assertRaises(TypeError):
                    persistent_transition(valid, bad, valid)
                with self.assertRaises(TypeError):
                    persistent_transition(valid, valid, bad)

    def test_fail_closed_on_mismatched_keys(self):
        a = make_obs()
        b = make_obs()
        b["grid_size"] = [4, 3]
        with self.assertRaisesRegex(ValueError, "Incompatible grid_size"):
            persistent_transition(a, b, a)
        b = make_obs()
        b["image_size"] = [200, 100]
        with self.assertRaisesRegex(ValueError, "Incompatible image_size"):
            persistent_transition(a, a, b)
        b = make_obs()
        b["bounds"] = [1, 0, 100, 100]
        with self.assertRaisesRegex(ValueError, "Incompatible bounds"):
            persistent_transition(a, b, a)

    def test_fail_closed_on_invalid_grid_image_bounds(self):
        base = make_obs()
        cases = [
            ("grid_size", [True, 3]),
            ("grid_size", [0, 3]),
            ("grid_size", [3]),
            ("grid_size", "3,3"),
            ("image_size", [100, True]),
            ("image_size", [100, 0]),
            ("image_size", [100, 100, 1]),
            ("bounds", [0, 0, 100]),
            ("bounds", [0, 0, float("nan"), 100]),
            ("bounds", [0, 0, float("inf"), 100]),
            ("bounds", [True, 0, 100, 100]),
        ]
        for key, bad in cases:
            with self.subTest(key=key, bad=bad):
                obs = copy.deepcopy(base)
                obs[key] = bad
                with self.assertRaises(ValueError):
                    persistent_transition(obs, obs, obs)

    def test_fail_closed_on_bad_thresholds(self):
        valid = make_obs()
        for bad in (True, False, -1, -0.1, float("nan"), float("inf"), float("-inf"), "35", None, []):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    persistent_transition(valid, valid, valid, threshold=bad)
                with self.assertRaises(ValueError):
                    persistent_transition(valid, valid, valid, stability=bad)

    def test_fail_closed_on_malformed_rgb_grids(self):
        valid = make_obs()
        # missing raw_rgb
        for key in ("raw_rgb",):
            obs = copy.deepcopy(valid)
            del obs[key]
            with self.assertRaises(ValueError):
                persistent_transition(obs, valid, valid)
        # empty
        empty = make_obs(rgb=[])
        with self.assertRaises(ValueError):
            persistent_transition(empty, empty, empty)
        # ragged
        ragged = make_obs()
        ragged["raw_rgb"][1] = ragged["raw_rgb"][1][:2]
        with self.assertRaises(ValueError):
            persistent_transition(ragged, ragged, ragged)
        # non-list rows
        bad_row = make_obs()
        bad_row["raw_rgb"][0] = "not a list"
        with self.assertRaises(ValueError):
            persistent_transition(bad_row, bad_row, bad_row)
        # invalid samples
        for bad_sample in ([True, 0, 0], [0, 0], [0, 0, 0, 0], [1.0, 0, 0], [-1, 0, 0], [256, 0, 0], "rgb", None):
            with self.subTest(sample=bad_sample):
                a = make_obs()
                b = make_obs()
                b["raw_rgb"][1][1] = bad_sample
                with self.assertRaises(ValueError):
                    persistent_transition(a, b, a)

    def test_pure_synthetic_valid_path_unmutated_no_verification_claims(self):
        a_rgb = [[[10, 20, 30] for _ in range(3)] for _ in range(3)]
        b_rgb = copy.deepcopy(a_rgb)
        b_rgb[1][1] = [100, 100, 100]
        c_rgb = copy.deepcopy(b_rgb)
        c_rgb[1][1] = [101, 100, 100]  # small change, should be transient or persistent depending on stability

        a = make_obs(a_rgb)
        b = make_obs(b_rgb)
        c = make_obs(c_rgb)

        a_copy = copy.deepcopy(a)
        b_copy = copy.deepcopy(b)
        c_copy = copy.deepcopy(c)

        result = persistent_transition(a, b, c, threshold=30, stability=10)

        # inputs unmutated
        self.assertEqual(a, a_copy)
        self.assertEqual(b, b_copy)
        self.assertEqual(c, c_copy)

        self.assertIn("status", result)
        self.assertTrue(result["persistent_changes_are_candidates_only"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["board_transition_verified"])
        self.assertFalse(result["game_taps_enabled"])
        # no other verification claims
        for key in result:
            if "verified" in key or "gameplay" in key or "live" in key or "tap" in key:
                self.assertFalse(result[key], f"{key} should not claim verification")

    def test_unchanged_boards_report_no_persistent(self):
        obs = make_obs()
        result = persistent_transition(obs, obs, obs)
        self.assertEqual(result["status"], "NO_PERSISTENT_CHANGE")
        self.assertEqual(result["persistent_changes"], 0)
        self.assertFalse(result["game_taps_enabled"])

    def test_edge_vs_interior_classification(self):
        a = make_obs()
        b = make_obs()
        c = make_obs()
        # edge change persistent
        b["raw_rgb"][0][0] = [200, 0, 0]
        c["raw_rgb"][0][0] = [200, 0, 0]
        result = persistent_transition(a, b, c, threshold=50, stability=5)
        self.assertEqual(result["persistent_edge_changes"], 1)
        self.assertEqual(result["persistent_interior_changes"], 0)
        self.assertEqual(result["status"], "PERSISTENT_EDGE_CHANGES_ONLY")


if __name__ == "__main__":
    unittest.main()
