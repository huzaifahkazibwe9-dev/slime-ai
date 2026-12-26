import json
import tempfile
import unittest
from pathlib import Path

from capture_pipeline import load_capture_config, run_capture_pipeline


class CapturePipelineAdditionalEdgeCaseTests(unittest.TestCase):
    def write_config(self, root, value):
        path = Path(root) / "capture.json"
        path.write_text(json.dumps(value) if not isinstance(value, str) else value)
        return path

    def test_rejects_non_dict_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_config(directory, ["not", "a", "dict"])
            with self.assertRaisesRegex(ValueError, "JSON object"):
                load_capture_config(path)

    def test_rejects_non_list_panel_bounds(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_config(directory, {
                "panel_bounds": "not-a-list",
                "capture_session_id": "session-abc",
                "captured_at": "2026-11-23T12:30:00+03:00",
            })
            with self.assertRaisesRegex(ValueError, "four integer coordinates"):
                load_capture_config(path)

    def test_rejects_wrong_length_panel_bounds(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_config(directory, {
                "panel_bounds": [10, 20, 900],
                "capture_session_id": "session-abc",
                "captured_at": "2026-11-23T12:30:00+03:00",
            })
            with self.assertRaisesRegex(ValueError, "four integer coordinates"):
                load_capture_config(path)

    def test_rejects_bool_in_panel_bounds(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_config(directory, {
                "panel_bounds": [10, 20, True, 600],
                "capture_session_id": "session-abc",
                "captured_at": "2026-11-23T12:30:00+03:00",
            })
            with self.assertRaisesRegex(ValueError, "four integer coordinates"):
                load_capture_config(path)

    def test_rejects_empty_or_whitespace_session_id(self):
        for bad_id in ("", "   ", "\t", None):
            with self.subTest(bad_id=repr(bad_id)):
                with tempfile.TemporaryDirectory() as directory:
                    path = self.write_config(directory, {
                        "panel_bounds": [10, 20, 900, 600],
                        "capture_session_id": bad_id,
                        "captured_at": "2026-11-23T12:30:00+03:00",
                    })
                    with self.assertRaises(ValueError):
                        load_capture_config(path)

    def test_rejects_invalid_timestamp_formats(self):
        for bad_ts in ("not-a-date", "2026-11-23", ""):
            with self.subTest(bad_ts=bad_ts):
                with tempfile.TemporaryDirectory() as directory:
                    path = self.write_config(directory, {
                        "panel_bounds": [10, 20, 900, 600],
                        "capture_session_id": "session-abc",
                        "captured_at": bad_ts,
                    })
                    with self.assertRaises(ValueError):
                        load_capture_config(path)

    def test_pure_synthetic_valid_path_unmutated_and_no_side_effects(self):
        with tempfile.TemporaryDirectory() as directory:
            original = {
                "panel_bounds": [10, 20, 900, 600],
                "capture_session_id": "session-abc",
                "captured_at": "2026-11-23T12:30:00+03:00",
            }
            path = self.write_config(directory, original)
            before = path.read_text()
            result = load_capture_config(path)
            after = path.read_text()

        self.assertEqual(before, after)
        self.assertEqual(result["panel_bounds"], original["panel_bounds"])
        self.assertEqual(result["capture_session_id"], original["capture_session_id"])
        self.assertEqual(result["captured_at"], original["captured_at"])
        # Advisory only: no gameplay verification or tap flags are set by this loader.
        self.assertNotIn("gameplay_verified", result)
        self.assertNotIn("game_taps_enabled", result)
        self.assertNotIn("live_execution_allowed", result)

    def test_run_capture_pipeline_rejects_malformed_config_before_subprocess(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            screenshot = root / "source.jpg"
            screenshot.write_bytes(b"placeholder")
            path = self.write_config(directory, {
                "panel_bounds": [10, 20, 900, 600],
                # missing session
                "captured_at": "2026-11-23T12:30:00+03:00",
            })
            with self.assertRaises(ValueError):
                run_capture_pipeline(screenshot, path)


if __name__ == "__main__":
    unittest.main()
