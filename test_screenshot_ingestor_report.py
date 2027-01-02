#!/usr/bin/env python3
"""Unit tests for screenshot_ingestor.ingest_report.

Non-breaking advisory wrapper. Surfaces TypeError/ValueError/OSError/
JSONDecodeError/UnidentifiedImageError as ok=False. Synthetic offline
fixtures only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from screenshot_ingestor import ingest, ingest_report


class TestIngestReport(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        # Minimal valid 10x10 RGB image (room for 3x3 sampling)
        self.img_path = self.root / "board.png"
        Image.new("RGB", (20, 20), (100, 150, 200)).save(self.img_path)

        # Minimal valid calibration (baseline)
        self.baseline_path = self.root / "baseline.json"
        baseline = {
            "grid_size": [1, 1],
            "bounds": [2, 2, 15, 15],
        }
        self.baseline_path.write_text(json.dumps(baseline))

        self.output_path = self.root / "observation.json"

    def test_valid_synthetic_success(self):
        report = ingest_report(
            self.img_path, self.baseline_path, self.output_path
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("board", report["result"])
        self.assertIn("source_sha256", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying also carries the flags
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])
        # Output file was written
        self.assertTrue(self.output_path.is_file())

    def test_bad_image_path_type_error(self):
        report = ingest_report(123, self.baseline_path, self.output_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("image_path must be a string or Path", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_bad_baseline_path_type_error(self):
        report = ingest_report(self.img_path, 456, self.output_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("baseline_path must be a string or Path", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_missing_image_file(self):
        missing = self.root / "missing.png"
        report = ingest_report(missing, self.baseline_path, self.output_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_invalid_baseline_json(self):
        bad_baseline = self.root / "bad.json"
        bad_baseline.write_text("{not valid json")
        report = ingest_report(self.img_path, bad_baseline, self.output_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])

    def test_non_dict_baseline(self):
        bad_baseline = self.root / "list.json"
        bad_baseline.write_text(json.dumps([1, 2, 3]))
        report = ingest_report(self.img_path, bad_baseline, self.output_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Calibration must be a dict", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_invalid_image_content(self):
        bad_img = self.root / "not_image.png"
        bad_img.write_text("this is not a PNG")
        report = ingest_report(bad_img, self.baseline_path, self.output_path)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_flags_present_on_error(self):
        report = ingest_report(None, None, None)
        self.assertFalse(report["ok"])
        self.assertIn("game_taps_enabled", report)
        self.assertIn("live_execution_allowed", report)
        self.assertIn("gameplay_verified", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_contract_unchanged(self):
        # Direct call still works and returns the same dict structure
        result = ingest(self.img_path, self.baseline_path, self.output_path)
        self.assertIsInstance(result, dict)
        self.assertIn("board", result)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
