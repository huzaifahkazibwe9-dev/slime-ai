import math
import tempfile
import unittest
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from screenshot_ingestor import classify_rgb, extract_board


class ScreenshotIngestorAdditionalEdgeCaseTests(unittest.TestCase):
    def test_classify_rgb_rejects_non_sequence(self):
        for bad in (None, 42, "rgb", True, 3.14):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    classify_rgb(bad)

    def test_classify_rgb_rejects_wrong_length(self):
        for bad in ([], [1, 2], [1, 2, 3, 4], (1,), (1, 2, 3, 4)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    classify_rgb(bad)

    def test_classify_rgb_rejects_bool_and_non_numeric_channels(self):
        for bad in ((True, 0, 0), (0, False, 0), (0, 0, "red"), (0, 0, None), (0, 0, [])):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    classify_rgb(bad)

    def test_classify_rgb_rejects_non_finite_channels(self):
        for bad in ((float("nan"), 0, 0), (0, float("inf"), 0), (0, 0, float("-inf"))):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    classify_rgb(bad)

    def test_classify_rgb_accepts_boundary_finite_values(self):
        # Values outside 0-255 are still finite numbers; classification should not raise.
        result = classify_rgb((300, -10, 128))
        self.assertIsInstance(result, str)
        result2 = classify_rgb((0.0, 0.0, 0.0))
        self.assertEqual(result2, "dark")

    def test_extract_board_rejects_non_finite_bounds(self):
        with tempfile.TemporaryDirectory() as directory:
            img_path = Path(directory) / "small.png"
            Image.new("RGB", (20, 20), (128, 128, 128)).save(img_path)
            for bad_bounds in (
                [1, 1, float("nan"), 10],
                [1, float("inf"), 10, 10],
                [float("-inf"), 1, 10, 10],
            ):
                with self.subTest(bounds=bad_bounds):
                    calibration = {"grid_size": [1, 1], "bounds": bad_bounds}
                    with self.assertRaises(ValueError):
                        extract_board(img_path, calibration)

    def test_extract_board_rejects_bool_grid_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            img_path = Path(directory) / "small.png"
            Image.new("RGB", (20, 20), (128, 128, 128)).save(img_path)
            for bad_grid in ([True, 1], [1, True], [False, 2]):
                with self.subTest(grid=bad_grid):
                    calibration = {"grid_size": bad_grid, "bounds": [1, 1, 10, 10]}
                    with self.assertRaises(ValueError):
                        extract_board(img_path, calibration)

    def test_extract_board_synthetic_success_leaves_no_gameplay_claims(self):
        """Pure synthetic image path confirms extract_board returns structural data
        without claiming gameplay verification or enabling taps.
        """
        with tempfile.TemporaryDirectory() as directory:
            img_path = Path(directory) / "solid.png"
            Image.new("RGB", (30, 30), (200, 50, 50)).save(img_path)  # reddish
            calibration = {"grid_size": [2, 2], "bounds": [2, 2, 25, 25]}
            result = extract_board(img_path, calibration)
            self.assertIn("board", result)
            self.assertEqual(len(result["board"]), 2)
            self.assertEqual(len(result["board"][0]), 2)
            # No gameplay verification flags are present or set to true.
            self.assertNotIn("gameplay_verified", result)
            self.assertNotIn("game_taps_enabled", result)
            self.assertNotIn("live_execution_allowed", result)
            # Board contains colour labels only.
            for row in result["board"]:
                for cell in row:
                    self.assertIsInstance(cell, str)

    def test_extract_board_rejects_zero_byte_image(self):
        """Zero-byte file is not a valid image and must fail closed."""
        with tempfile.TemporaryDirectory() as directory:
            img_path = Path(directory) / "zero.png"
            img_path.write_bytes(b"")
            calibration = {"grid_size": [1, 1], "bounds": [1, 1, 5, 5]}
            with self.assertRaises((UnidentifiedImageError, OSError)):
                extract_board(img_path, calibration)

    def test_extract_board_rejects_non_image_content(self):
        """Plain text or garbage content must not be accepted as an image."""
        with tempfile.TemporaryDirectory() as directory:
            img_path = Path(directory) / "fake.png"
            img_path.write_text("this is not a PNG or JPEG")
            calibration = {"grid_size": [1, 1], "bounds": [1, 1, 5, 5]}
            with self.assertRaises((UnidentifiedImageError, OSError)):
                extract_board(img_path, calibration)

    def test_extract_board_rejects_truncated_image(self):
        """Truncated image data must fail closed rather than produce partial results."""
        with tempfile.TemporaryDirectory() as directory:
            good_path = Path(directory) / "good.png"
            Image.new("RGB", (20, 20), (100, 100, 100)).save(good_path)
            data = good_path.read_bytes()
            trunc_path = Path(directory) / "truncated.png"
            trunc_path.write_bytes(data[: max(1, len(data) // 2)])
            calibration = {"grid_size": [1, 1], "bounds": [1, 1, 5, 5]}
            with self.assertRaises((UnidentifiedImageError, OSError)):
                extract_board(trunc_path, calibration)

    def test_extract_board_rejects_bounds_outside_image_dimensions(self):
        """Bounds that exceed image size are rejected."""
        with tempfile.TemporaryDirectory() as directory:
            img_path = Path(directory) / "small.png"
            Image.new("RGB", (10, 10), (128, 128, 128)).save(img_path)
            # right/bottom beyond width-1 / height-1
            calibration = {"grid_size": [1, 1], "bounds": [1, 1, 15, 15]}
            with self.assertRaises(ValueError):
                extract_board(img_path, calibration)


if __name__ == "__main__":
    unittest.main()
