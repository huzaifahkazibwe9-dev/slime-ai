"""Synthetic fail-closed regressions for region_graph.audit_file.

Uses only in-memory / tempfile inputs. No private fixtures or gameplay taps.
"""
import json
import tempfile
import unittest
from pathlib import Path

from region_graph import audit_file


class RegionGraphAuditFileFailClosedTests(unittest.TestCase):
    def test_non_path_source_raises_before_filesystem(self):
        for bad in (None, 1, 3.14, [], {}, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    audit_file(source_path=bad)
                self.assertIn("source_path", str(cm.exception))

    def test_non_path_output_raises_before_filesystem(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "obs.json"
            source.write_text(json.dumps({"board": [["a"]], "counts": {"a": 1}}))
            for bad in (None, 1, [], {}):
                with self.subTest(bad=type(bad).__name__):
                    with self.assertRaises(TypeError) as cm:
                        audit_file(source_path=source, output_path=bad)
                    self.assertIn("output_path", str(cm.exception))

    def test_non_object_source_json_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "obs.json"
            source.write_text(json.dumps(["not", "an", "object"]))
            with self.assertRaises(ValueError) as cm:
                audit_file(source_path=source, output_path=Path(tmp) / "out.json")
            self.assertIn("object", str(cm.exception))

    def test_valid_synthetic_board_writes_report_without_taps(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "obs.json"
            board = [["red", "red"], ["blue", None]]
            source.write_text(json.dumps({
                "board": board,
                "counts": {"red": 2, "blue": 1},
            }))
            out = Path(tmp) / "report.json"
            audit_file(source_path=source, output_path=out)
            self.assertTrue(out.exists())
            report = json.loads(out.read_text())
            self.assertEqual(report["region_count"], 2)
            self.assertFalse(report["gameplay_verified"])
            self.assertFalse(report["game_taps_enabled"])
            self.assertTrue(report["checks"]["source_colour_counts_match"])


if __name__ == "__main__":
    unittest.main()
