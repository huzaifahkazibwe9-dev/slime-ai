import unittest
from region_graph import build_region_graph


class RegionGraphTests(unittest.TestCase):
    def test_single_region_has_no_neighbors(self):
        report = build_region_graph([["a", "a"], ["a", "a"]])
        self.assertEqual(report["region_count"], 1)
        self.assertEqual(report["regions"][0]["neighbor_count"], 0)

    def test_region_bounds_cover_all_cells(self):
        report = build_region_graph([["a", "a", "b"], ["a", None, "b"], ["c", "c", "b"]])
        by_colour = {region["colour"]: region for region in report["regions"]}
        self.assertEqual(by_colour["a"]["bounds"], [0, 0, 1, 1])
        self.assertEqual(by_colour["b"]["bounds"], [0, 2, 2, 2])
        self.assertEqual(by_colour["c"]["bounds"], [2, 0, 2, 1])

    def test_perimeter_and_boundary_counts_match_irregular_regions(self):
        report = build_region_graph([["a", "a", "b"], ["a", None, "b"], ["c", "c", "b"]])
        by_colour = {region["colour"]: region for region in report["regions"]}
        self.assertEqual((by_colour["a"]["perimeter"], by_colour["a"]["boundary_cells"]), (8, 3))
        self.assertEqual((by_colour["b"]["perimeter"], by_colour["b"]["boundary_cells"]), (8, 3))
        self.assertEqual((by_colour["c"]["perimeter"], by_colour["c"]["boundary_cells"]), (6, 2))

    def test_two_regions_share_border(self):
        report = build_region_graph([["a", "b"], ["a", "b"]])
        self.assertEqual(report["region_count"], 2)
        self.assertEqual(len(report["adjacency_edges"]), 1)
        self.assertEqual(report["adjacency_edges"][0]["shared_border"], 2)

    def test_diagonal_same_colour_cells_are_separate_regions(self):
        report = build_region_graph([["a", "b"], ["b", "a"]])
        self.assertEqual(report["region_count"], 4)
        self.assertTrue(all(r["size"] == 1 for r in report["regions"]))
        self.assertEqual(len(report["adjacency_edges"]), 4)

        colours = {r["id"]: r["colour"] for r in report["regions"]}
        for edge in report["adjacency_edges"]:
            self.assertNotEqual(
                colours[edge["region_a"]],
                colours[edge["region_b"]]
            )

    def test_perimeter_of_two_by_two_region(self):
        report = build_region_graph([["a", "a"], ["a", "a"]])
        self.assertEqual(report["regions"][0]["perimeter"], 8)

    def test_sizes_cover_all_cells(self):
        report = build_region_graph([["a", "b", "b"], ["a", "c", "b"]])
        self.assertEqual(sum(x["size"] for x in report["regions"]), 6)
        self.assertTrue(report["checks"]["region_sizes_sum_to_board"])

    def test_adjacency_is_symmetric(self):
        report = build_region_graph([["a", "b"], ["c", "b"]])
        self.assertTrue(report["checks"]["adjacency_is_symmetric"])

    def test_gameplay_stays_disabled(self):
        report = build_region_graph([["a"]])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])

    def test_rejects_ragged_board(self):
        with self.assertRaises(ValueError):
            build_region_graph([["a", "b"], ["c"]])

    def test_rejects_whitespace_only_colour(self):
        with self.assertRaises(ValueError):
            build_region_graph([["   "]])

    def test_rejects_empty_string_colour(self):
        with self.assertRaises(ValueError):
            build_region_graph([[""]])

    def test_rejects_non_string_colour(self):
        with self.assertRaises(TypeError):
            build_region_graph([[42]])

    def test_rejects_non_list_board(self):
        for bad in (None, "board", 42, {"a": 1}, True):
            with self.assertRaises(TypeError):
                build_region_graph(bad)

    def test_allows_none_as_empty_cell(self):
        report = build_region_graph([[None, "a"], ["a", None]])
        self.assertEqual(report["empty_cells"], 2)
        self.assertEqual(report["occupied_cells"], 2)
        self.assertEqual(report["region_count"], 2)

    def test_preserves_labels_with_internal_whitespace(self):
        report = build_region_graph([["red blue"]])
        self.assertEqual(report["regions"][0]["colour"], "red blue")


if __name__ == "__main__":
    unittest.main()
