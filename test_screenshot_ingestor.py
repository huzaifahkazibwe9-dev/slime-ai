import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image, UnidentifiedImageError

from screenshot_ingestor import classify_rgb, extract_board, ingest, median_rgb


class ScreenshotIngestorTests(unittest.TestCase):
    def test_white_classification(self):
        self.assertEqual(classify_rgb((245, 245, 245)), "white")

    def test_extract_board_rejects_non_image_and_empty_files(self):
        """Confirm extract_board fails closed on non-image content and zero-byte files."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            text_path = root / "not_an_image.txt"
            empty_path = root / "empty.png"
            text_path.write_text("this is not a PNG or JPEG")
            empty_path.write_bytes(b"")

            calibration = {"grid_size": [1, 1], "bounds": [1, 1, 2, 2]}

            with self.assertRaises(UnidentifiedImageError):
                extract_board(text_path, calibration)
            with self.assertRaises(UnidentifiedImageError):
                extract_board(empty_path, calibration)

    def test_median_rgb_rejects_invalid_inputs(self):
        from PIL import Image
        with self.assertRaises(TypeError):
            median_rgb(None, 1, 1)
        img = Image.new("RGB", (5, 5), (0, 0, 0))
        with self.assertRaises(TypeError):
            median_rgb(img, True, 1)
        with self.assertRaises(ValueError):
            median_rgb(img, 0, 1)
        with self.assertRaises(ValueError):
            median_rgb(img, 4, 1)
        result = median_rgb(img, 2, 2)
        self.assertEqual(result, (0, 0, 0))

    def test_extract_board_rejects_invalid_calibration_before_filesystem(self):
        """Confirm extract_board raises TypeError on non-dict calibration
        before any filesystem access. Consistent with load_observation hardening.
        """
        with self.assertRaises(TypeError):
            extract_board("/tmp/any.png", None)
        with self.assertRaises(TypeError):
            extract_board("/tmp/any.png", "not-a-dict")
        with self.assertRaises(TypeError):
            extract_board("/tmp/any.png", 42)
        with self.assertRaises(TypeError):
            extract_board("/tmp/any.png", [])

    def test_extract_board_rejects_truncated_png_header(self):
        """Confirm extract_board fails closed on a truncated PNG that is not a valid image."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            truncated = root / "truncated.png"
            # Minimal PNG signature + incomplete IHDR
            truncated.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 8)
            calibration = {"grid_size": [1, 1], "bounds": [1, 1, 2, 2]}
            with self.assertRaises(UnidentifiedImageError):
                extract_board(truncated, calibration)

    def test_extract_board_rejects_bounds_outside_image(self):
        """Confirm extract_board fails closed when calibration bounds exceed the image dimensions."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            img_path = root / "small.png"
            Image.new("RGB", (10, 10), (255, 255, 255)).save(img_path)
            # Bounds that go beyond the image (need room for 3x3)
            bad_calibration = {"grid_size": [1, 1], "bounds": [1, 1, 20, 20]}
            with self.assertRaises(ValueError) as cm:
                extract_board(img_path, bad_calibration)
            self.assertIn("inside the screenshot", str(cm.exception))

    def test_extract_board_rejects_directory_path(self):
        """Confirm extract_board fails closed when given a directory instead of a file."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            calibration = {"grid_size": [1, 1], "bounds": [1, 1, 2, 2]}
            with self.assertRaises((FileNotFoundError, IsADirectoryError)):
                extract_board(root, calibration)

    def test_extract_board_rejects_invalid_grid_size(self):
        """Confirm extract_board fails closed on malformed grid_size values."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            img_path = root / "valid.png"
            Image.new("RGB", (20, 20), (128, 128, 128)).save(img_path)

            base = {"bounds": [1, 1, 10, 10]}

            for bad in (
                None,
                "not-a-list",
                [1],
                [1, 1, 1],
                [0, 1],
                [-1, 1],
                [1.5, 1],
                [True, 1],
                [1, True],
            ):
                cal = {**base, "grid_size": bad}
                with self.assertRaises(ValueError):
                    extract_board(img_path, cal)

    def test_extract_board_rejects_invalid_bounds(self):
        """Confirm extract_board fails closed on malformed or out-of-range bounds."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            img_path = root / "valid.png"
            Image.new("RGB", (20, 20), (128, 128, 128)).save(img_path)

            base = {"grid_size": [1, 1]}

            for bad in (
                None,
                "not-a-list",
                [1, 1, 10],
                [1, 1, 10, 10, 5],
                [1, 1, float("nan"), 10],
                [1, 1, float("inf"), 10],
                [10, 1, 5, 10],  # unordered
                [1, 1, 20, 10],  # exceeds right edge
                [0, 1, 10, 10],  # left < 1
            ):
                cal = {**base, "bounds": bad}
                with self.assertRaises(ValueError):
                    extract_board(img_path, cal)


    def test_extract_board_synthetic_positive_case_no_gameplay_claim(self):
        """Confirm extract_board produces a well-formed provisional board from a synthetic image.
        Output contains no gameplay_verified or tap-enabling flags. Tempfile only.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            img_path = root / "synthetic.png"
            Image.new("RGB", (30, 30), (220, 40, 40)).save(img_path)

            calibration = {"grid_size": [2, 2], "bounds": [2, 2, 20, 20]}
            result = extract_board(img_path, calibration)

            self.assertEqual(result["grid_size"], [2, 2])
            self.assertEqual(result["image_size"], [30, 30])
            self.assertEqual(len(result["board"]), 2)
            self.assertTrue(all(len(row) == 2 for row in result["board"]))
            self.assertIn("red", result["counts"])
            self.assertEqual(result["counts"]["red"], 4)
            self.assertEqual(result["sampling_method"], "numpy_vectorized_3x3_median")
            # Must not claim gameplay verification or enable taps.
            self.assertNotIn("gameplay_verified", result)
            self.assertNotIn("game_taps_enabled", result)
            self.assertNotIn("actions_performed", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
