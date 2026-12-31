import tempfile
import unittest
from pathlib import Path

from PIL import Image

from calibrate_shooter_panel import create_preview, create_preview_report


class CreatePreviewReportTests(unittest.TestCase):
    def _write_tiny_image(self, path):
        img = Image.new("RGB", (200, 150), color=(100, 150, 200))
        img.save(path)

    def test_synthetic_success_preserves_contract_and_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            output = root / "preview.png"
            self._write_tiny_image(source)

            report = create_preview_report(source, output, step=50, max_width=400)

            self.assertTrue(report["ok"])
            self.assertIsNone(report["error"])
            self.assertIs(report["game_taps_enabled"], False)
            self.assertIs(report["live_execution_allowed"], False)
            self.assertIs(report["gameplay_verified"], False)

            result = report["result"]
            self.assertIsInstance(result, dict)
            self.assertIn("source_size", result)
            self.assertIn("preview_size", result)
            self.assertIn("scale", result)
            self.assertIn("grid_step_source_pixels", result)
            self.assertIn("output", result)
            self.assertIs(result["game_taps_enabled"], False)
            self.assertIs(result["live_execution_allowed"], False)
            self.assertIs(result["gameplay_verified"], False)
            self.assertEqual(result["grid_step_source_pixels"], 50)
            self.assertTrue(Path(result["output"]).is_file())

    def test_underlying_contract_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            output = root / "preview.png"
            self._write_tiny_image(source)

            direct = create_preview(source, output, step=100, max_width=1400)
            report = create_preview_report(source, output, step=100, max_width=1400)

        self.assertEqual(set(direct.keys()), set(report["result"].keys()))
        for key in direct:
            if key not in ("output",):  # path string may differ only in identity
                self.assertEqual(direct[key], report["result"][key])

    def test_typeerror_paths_surface_as_ok_false(self):
        invalid_sources = [None, 42, 3.14, True, [], {}, object()]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out.png"
            for bad in invalid_sources:
                with self.subTest(bad=type(bad).__name__):
                    report = create_preview_report(bad, output)
                    self.assertFalse(report["ok"])
                    self.assertIsNone(report["result"])
                    self.assertIsInstance(report["error"], str)
                    self.assertIn("source", report["error"].lower())
                    self.assertIs(report["game_taps_enabled"], False)
                    self.assertIs(report["live_execution_allowed"], False)
                    self.assertIs(report["gameplay_verified"], False)

    def test_valueerror_on_bad_step_and_width(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            output = root / "out.png"
            self._write_tiny_image(source)

            for bad_step in [0, 5, 9, -1]:
                with self.subTest(step=bad_step):
                    report = create_preview_report(source, output, step=bad_step)
                    self.assertFalse(report["ok"])
                    self.assertIsNone(report["result"])
                    self.assertIn("step", report["error"].lower())
                    self.assertIs(report["game_taps_enabled"], False)

            for bad_width in [0, 100, 199, -50]:
                with self.subTest(width=bad_width):
                    report = create_preview_report(source, output, max_width=bad_width)
                    self.assertFalse(report["ok"])
                    self.assertIn("width", report["error"].lower())
                    self.assertIs(report["live_execution_allowed"], False)

    def test_file_not_found_surfaces_as_ok_false(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "does_not_exist.png"
            output = Path(directory) / "out.png"
            report = create_preview_report(missing, output)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_flags_present_on_error_and_success(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            output = root / "out.png"
            self._write_tiny_image(source)
            success = create_preview_report(source, output)
            failure = create_preview_report(None, output)
        for report in (success, failure):
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertIs(report["game_taps_enabled"], False)
            self.assertIs(report["live_execution_allowed"], False)
            self.assertIs(report["gameplay_verified"], False)


if __name__ == "__main__":
    unittest.main()
