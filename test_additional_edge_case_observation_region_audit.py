import json
import tempfile
import unittest
from pathlib import Path

from observation_region_audit import audit_observation, audit_file


class AdditionalObservationRegionAuditEdgeCases(unittest.TestCase):
    def setUp(self):
        self.valid = {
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

    def test_rejects_missing_or_malformed_grid_size(self):
        for bad in (None, [], [1], [1, 2, 3], [True, 2], [1.5, 2], [0, 2], [-1, 2]):
            data = dict(self.valid)
            data["grid_size"] = bad
            with self.subTest(bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    audit_observation(data)

    def test_rejects_missing_or_malformed_image_size_and_bounds(self):
        for key, bad in (
            ("image_size", None),
            ("image_size", [1]),
            ("image_size", [True, 100]),
            ("image_size", [0, 100]),
            ("bounds", None),
            ("bounds", [1, 2, 3]),
            ("bounds", [True, 10, 100, 100]),
            ("bounds", [10, 10, 10, 100]),  # right <= left
        ):
            data = dict(self.valid)
            data[key] = bad
            with self.subTest(key=key, bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    audit_observation(data)

    def test_rejects_non_list_or_dimension_mismatched_board(self):
        for bad in (None, {}, "string", [["a"], ["b", "c"]]):  # ragged
            data = dict(self.valid)
            data["board"] = bad
            with self.subTest(bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    audit_observation(data)

        data = dict(self.valid)
        data["board"] = [["cyan", "white"], ["cyan", "white"]]  # height mismatch
        with self.assertRaises(ValueError):
            audit_observation(data)

    def test_rejects_missing_snapshot_id_or_counts_mismatch(self):
        data = dict(self.valid)
        del data["snapshot_id"]
        with self.assertRaises(ValueError):
            audit_observation(data)

        data = dict(self.valid)
        data["counts"] = {"cyan": 99}
        with self.assertRaisesRegex(ValueError, "colour counts"):
            audit_observation(data)

    def test_pure_synthetic_valid_path_unmutated_and_advisory(self):
        original = json.loads(json.dumps(self.valid))
        report = audit_observation(self.valid)
        self.assertEqual(self.valid, original)
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["colour_truth_verified"])
        self.assertFalse(report["planning_authorized"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["shooter_mapping_verified"])
        self.assertEqual(report["total_cells"], 6)

    def test_audit_file_rejects_malformed_json_before_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "bad.json"
            src.write_text("{not json")
            out = Path(tmp) / "out.json"
            with self.assertRaises(json.JSONDecodeError):
                audit_file(src, out)
            self.assertFalse(out.exists())

    def test_audit_file_does_not_mutate_source_on_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "obs.json"
            src.write_text(json.dumps(self.valid))
            before = src.read_text()
            out = Path(tmp) / "report.json"
            audit_file(src, out)
            self.assertEqual(src.read_text(), before)
            self.assertTrue(out.exists())
            written = json.loads(out.read_text())
            self.assertFalse(written["game_taps_enabled"])
            self.assertFalse(written["live_execution_allowed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
