#!/usr/bin/env python3
"""Additional fail-closed edge-case regressions for screenshot_observation_loader.

These tests use only pure in-memory or temporary synthetic data.
No private fixtures, device results, or human-reviewed labels are used.
GAME_TAPS_ENABLED and gameplay verification remain False.
"""
import json
import tempfile
import unittest
from pathlib import Path

from screenshot_observation_loader import load_observed_level


class ScreenshotObservationLoaderAdditionalEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.obs_path = self.root / "obs.json"
        self.shoot_path = self.root / "shoot.json"

        # Minimal valid synthetic observation (not a real capture)
        self.valid_obs = {
            "image_size": [100, 100],
            "grid_size": [2, 2],
            "bounds": [10, 10, 90, 90],
            "board": [["cyan", "white"], ["orange", "pink"]],
            "raw_rgb": [
                [[10, 180, 230], [245, 245, 245]],
                [[200, 120, 60], [240, 80, 220]],
            ],
            "counts": {"cyan": 1, "white": 1, "orange": 1, "pink": 1},
            "source_sha256": "a" * 64,
            "capture_session_id": "synthetic-session",
            "captured_at": "2026-12-23T00:00:00+00:00",
            "snapshot_id": "sha256:" + "a" * 64,
            "board_snapshot_id": "sha256:" + "a" * 64,
            "gameplay_verified": False,
            "vision_classification_verified": False,
            "game_taps_enabled": False,
        }
        self.valid_shoot = {
            "visible_shooters": [],
            "capture_provenance": {
                "verified": False,
                "source_sha256": "a" * 64,
                "capture_session_id": "synthetic-session",
                "captured_at": "2026-12-23T00:00:00+00:00",
            },
        }
        self.obs_path.write_text(json.dumps(self.valid_obs))
        self.shoot_path.write_text(json.dumps(self.valid_shoot))

    def tearDown(self):
        self.temp.cleanup()

    def test_level_must_be_int(self):
        with self.assertRaises(TypeError):
            load_observed_level(self.obs_path, self.shoot_path, level="39")
        with self.assertRaises(TypeError):
            load_observed_level(self.obs_path, self.shoot_path, level=39.0)
        with self.assertRaises(TypeError):
            load_observed_level(self.obs_path, self.shoot_path, level=True)

    def test_level_must_be_positive(self):
        with self.assertRaises(ValueError):
            load_observed_level(self.obs_path, self.shoot_path, level=0)
        with self.assertRaises(ValueError):
            load_observed_level(self.obs_path, self.shoot_path, level=-1)

    def test_paths_must_be_str_or_path(self):
        with self.assertRaises(TypeError):
            load_observed_level(123, self.shoot_path)
        with self.assertRaises(TypeError):
            load_observed_level(self.obs_path, None)
        with self.assertRaises(TypeError):
            load_observed_level([], self.shoot_path)

    def test_observation_must_be_dict(self):
        bad = self.root / "bad.json"
        bad.write_text(json.dumps(["not", "a", "dict"]))
        with self.assertRaises(TypeError):
            load_observed_level(bad, self.shoot_path)

    def test_grid_size_must_be_list_of_two_ints(self):
        for bad_grid in [None, "2,2", [2], [2, 2, 2], [2.0, 2], [True, 2], [-1, 2], [0, 2]]:
            data = dict(self.valid_obs)
            data["grid_size"] = bad_grid
            p = self.root / "grid.json"
            p.write_text(json.dumps(data))
            with self.assertRaises((TypeError, ValueError)):
                load_observed_level(p, self.shoot_path)

    def test_image_size_and_bounds_validation(self):
        data = dict(self.valid_obs)
        data["image_size"] = [10, 10]  # too small for bounds
        p = self.root / "img.json"
        p.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            load_observed_level(p, self.shoot_path)

        data = dict(self.valid_obs)
        data["bounds"] = [10, 10, 5, 90]  # right <= left
        p.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            load_observed_level(p, self.shoot_path)

    def test_board_row_count_mismatch(self):
        data = dict(self.valid_obs)
        data["board"] = [["cyan"]]  # only one row
        p = self.root / "board.json"
        p.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            load_observed_level(p, self.shoot_path)

    def test_shooter_data_must_be_dict(self):
        bad = self.root / "bad_shoot.json"
        bad.write_text(json.dumps(["list"]))
        with self.assertRaises(TypeError):
            load_observed_level(self.obs_path, bad)

    def test_valid_synthetic_path_remains_advisory(self):
        state, audit = load_observed_level(self.obs_path, self.shoot_path, level=39)
        self.assertFalse(audit.get("gameplay_verified", True))
        self.assertFalse(audit.get("game_taps_enabled", True))
        self.assertFalse(audit.get("vision_classification_verified", True))
        self.assertEqual(state.level, 39)
        self.assertFalse(state.colour_mappings_verified)
        # Confirm no mutation of source files
        self.assertEqual(json.loads(self.obs_path.read_text())["game_taps_enabled"], False)


if __name__ == "__main__":
    unittest.main()
