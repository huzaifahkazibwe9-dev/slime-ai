import unittest
import tempfile
import json
from pathlib import Path
from color_topology import analyze_board, audit_file


class ColourTopologyTests(unittest.TestCase):
    def test_single_region(self):
        report = analyze_board([["cyan", "cyan"], ["cyan", "cyan"]])
        self.assertEqual(report["component_counts"], {"cyan": 1})
        self.assertEqual(report["components"][0]["size"], 4)

    def test_diagonal_cells_are_separate(self):
        report = analyze_board([["red", "blue"], ["blue", "red"]])
        self.assertEqual(report["component_counts"]["red"], 2)
        self.assertEqual(report["component_counts"]["blue"], 2)

    def test_different_colours_are_separate(self):
        report = analyze_board([["white", "white", "cyan"]])
        self.assertEqual(report["component_counts"]["white"], 1)
        self.assertEqual(report["component_counts"]["cyan"], 1)

    def test_every_cell_is_accounted_for(self):
        report = analyze_board([
            ["a", "a", "b"],
            ["c", "b", "b"],
        ])
        self.assertEqual(report["total_cells"], 6)
        self.assertTrue(report["checks"]["all_cells_accounted_for"])
        self.assertTrue(report["checks"]["colour_counts_reconstructed"])

    def test_rejects_non_rectangular_board(self):
        with self.assertRaises(ValueError):
            analyze_board([["a", "b"], ["c"]])

    def test_gameplay_remains_disabled(self):
        report = analyze_board([["cyan"]])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["pixel_removal_verified"])
        self.assertFalse(report["game_taps_enabled"])

    def test_rejects_whitespace_only_colour(self):
        with self.assertRaises(ValueError) as ctx:
            analyze_board([["a", "   "], ["b", "c"]])
        self.assertIn("non-empty colour label", str(ctx.exception))

    def test_rejects_empty_colour(self):
        with self.assertRaises(ValueError):
            analyze_board([["a", ""], ["b", "c"]])

    def test_rejects_none_colour(self):
        with self.assertRaises(TypeError):
            analyze_board([["a", None], ["b", "c"]])

    def test_rejects_non_string_colour(self):
        with self.assertRaises(TypeError):
            analyze_board([["a", 42], ["b", "c"]])

    def test_rejects_non_list_board(self):
        for bad in (None, "board", 42, {"a": 1}, True):
            with self.assertRaises(TypeError):
                analyze_board(bad)

    def test_rejects_empty_board(self):
        with self.assertRaises(ValueError):
            analyze_board([])

    def test_rejects_empty_row(self):
        with self.assertRaises(ValueError):
            analyze_board([[]])

    def test_single_cell_component(self):
        report = analyze_board([["red"]])
        self.assertEqual(report["total_cells"], 1)
        self.assertEqual(report["components"][0]["size"], 1)
        self.assertEqual(report["components"][0]["edge_cells"], 1)
        self.assertTrue(report["components"][0]["edge_contact"])
        self.assertFalse(report["game_taps_enabled"])

    def test_accepts_colour_with_surrounding_whitespace(self):
        # Only pure whitespace is rejected; labels with non-whitespace content are preserved as-is.
        report = analyze_board([[" red "]])
        self.assertEqual(report["components"][0]["colour"], " red ")
        self.assertEqual(report["components"][0]["size"], 1)

    def test_audit_file_rejects_non_path_inputs(self):
        for bad in (None, 42, [], {}, True):
            with self.assertRaises(TypeError):
                audit_file(source_path=bad)
            with self.assertRaises(TypeError):
                audit_file(output_path=bad)

    def test_audit_file_rejects_non_object_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src.json"
            src.write_text(json.dumps(["not", "an", "object"]))
            with self.assertRaises(ValueError):
                audit_file(source_path=src, output_path=Path(tmp) / "out.json")


if __name__ == "__main__":
    unittest.main()
