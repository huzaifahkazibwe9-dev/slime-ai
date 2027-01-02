import json
import tempfile
import unittest
from pathlib import Path

from observation_region_audit import audit_observation, audit_file


class ObservationRegionAuditTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "image_size": [300, 200],
            "grid_size": [3, 2],
            "bounds": [10, 10, 290, 190],
            "board": [
                ["cyan", "cyan", "white"],
                ["cyan", "white", "white"],
            ],
            "raw_rgb": [
                [[10, 180, 230], [10, 180, 230], [245, 245, 245]],
                [[10, 180, 230], [245, 245, 245], [245, 245, 245]],
            ],
            "counts": {"cyan": 3, "white": 3},
            "source_sha256": "c" * 64,
            "snapshot_id": "sha256:" + "c" * 64,
            "board_snapshot_id": "sha256:" + "c" * 64,
            "gameplay_verified": False,
            "vision_classification_verified": False,
            "game_taps_enabled": False,
        }

    def test_builds_region_graph_from_screenshot_observation(self):
        report = audit_observation(self.data)
        self.assertEqual(report["total_cells"], 6)
        self.assertEqual(report["region_count"], 2)
        self.assertEqual(report["component_counts"], {"cyan": 1, "white": 1})
        self.assertEqual(report["snapshot_id"], self.data["snapshot_id"])
        self.assertTrue(all(report["integrity_checks"].values()))

    def test_diagonal_cells_do_not_merge_regions(self):
        data = dict(self.data)
        data["board"] = [
            ["cyan", "white", "cyan"],
            ["white", "cyan", "white"],
        ]
        data["raw_rgb"] = [
            [[10, 180, 230], [245, 245, 245], [10, 180, 230]],
            [[245, 245, 245], [10, 180, 230], [245, 245, 245]],
        ]
        data["counts"] = {"cyan": 3, "white": 3}
        report = audit_observation(data)
        self.assertEqual(report["region_count"], 6)

    def test_rejects_saved_colour_count_mismatch(self):
        self.data["counts"]["cyan"] = 99
        with self.assertRaisesRegex(ValueError, "colour counts"):
            audit_observation(self.data)

    def test_keeps_gameplay_and_colour_truth_unverified(self):
        report = audit_observation(self.data)
        self.assertFalse(report["colour_truth_verified"])
        self.assertFalse(report["shooter_mapping_verified"])
        self.assertFalse(report["planning_authorized"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])

    def test_rejects_non_dict_data_with_typeerror(self):
        for invalid in (None, [], "string", 42, True, 3.14):
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    audit_observation(invalid)

    def test_audit_file_rejects_non_path_inputs_before_filesystem_access(self):
        for invalid in (None, 42, [], {}, True, 3.14):
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(TypeError, "input_path must be a string or Path"):
                    audit_file(invalid, "unused")
                with self.assertRaisesRegex(TypeError, "output_path must be a string or Path"):
                    audit_file("unused", invalid)

    def test_audit_file_rejects_non_object_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "obs.json"
            src.write_text(json.dumps([1, 2, 3]))
            out = Path(tmp) / "report.json"
            with self.assertRaisesRegex(ValueError, "source JSON must be an object"):
                audit_file(src, out)
            self.assertFalse(out.exists())

    def test_audit_file_writes_synthetic_report_and_keeps_safety_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "obs.json"
            src.write_text(json.dumps(self.data))
            out = Path(tmp) / "report.json"
            report = audit_file(src, out)
            self.assertTrue(out.exists())
            written = json.loads(out.read_text())
            self.assertEqual(written["total_cells"], 6)
            self.assertFalse(written["game_taps_enabled"])
            self.assertFalse(written["gameplay_verified"])
            self.assertFalse(written["live_execution_allowed"])
            self.assertFalse(written["planning_authorized"])
            self.assertEqual(report["snapshot_id"], self.data["snapshot_id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
