#!/usr/bin/env python3
"""Synthetic offline regressions for shooter_detector path fail-closed checks.

These tests confirm TypeError is raised on non-path inputs before any
filesystem or Image.open access. No private fixtures or gameplay taps.
"""

import tempfile
import unittest
from pathlib import Path

import shooter_detector


class ShooterDetectorPathFailClosedTests(unittest.TestCase):
    def test_verify_panel_crop_rejects_non_path_inputs(self):
        for bad in (None, 123, 1.5, True, [], {}, object()):
            with self.assertRaises(TypeError):
                shooter_detector.verify_panel_crop(bad, "panel.png", [0, 0, 10, 10])
            with self.assertRaises(TypeError):
                shooter_detector.verify_panel_crop("source.png", bad, [0, 0, 10, 10])

    def test_extract_panel_crop_rejects_non_path_inputs(self):
        for bad in (None, 123, 1.5, True, [], {}, object()):
            with self.assertRaises(TypeError):
                shooter_detector.extract_panel_crop(bad, [0, 0, 10, 10])
            with self.assertRaises(TypeError):
                shooter_detector.extract_panel_crop("source.png", [0, 0, 10, 10], bad)

    def test_load_user_confirmed_bonded_groups_rejects_non_path(self):
        for bad in (None, 123, 1.5, True, [], {}, object()):
            with self.assertRaises(TypeError):
                shooter_detector.load_user_confirmed_bonded_groups(bad, ["s1"])

    def test_load_user_confirmed_bonded_groups_missing_file_returns_not_configured(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "no-such-config.json"
            groups, reason = shooter_detector.load_user_confirmed_bonded_groups(
                missing, ["s1"]
            )
            self.assertEqual(groups, [])
            self.assertEqual(reason, "not_configured")


if __name__ == "__main__":
    unittest.main()
