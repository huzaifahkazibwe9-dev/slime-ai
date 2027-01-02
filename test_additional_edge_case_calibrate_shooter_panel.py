#!/usr/bin/env python3
"""Additional edge-case regressions for calibrate_shooter_panel.create_preview.

Cover fail-closed TypeError/ValueError on non-integer step, non-positive/small step,
non-integer or too-small max_width, and non-path source/output. Pure early-reject
paths never reach filesystem access or PIL image operations. No gameplay
verification flags exist or are claimed. GAME_TAPS_ENABLED remains False.
Offline/advisory only. No private fixtures or real screenshots required.
"""

import unittest
from pathlib import Path

import calibrate_shooter_panel


class AdditionalEdgeCaseCalibrateShooterPanelTests(unittest.TestCase):
    def test_create_preview_rejects_non_integer_step(self):
        for bad in (None, "100", 100.0, True, False, [], {}, object()):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError) as cm:
                    calibrate_shooter_panel.create_preview(
                        source="synthetic.png",
                        output="out.png",
                        step=bad,
                    )
                self.assertIn("Grid step must be an integer", str(cm.exception))

    def test_create_preview_rejects_small_step(self):
        for bad in (0, 1, 5, 9, -1, -10):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as cm:
                    calibrate_shooter_panel.create_preview(
                        source="synthetic.png",
                        output="out.png",
                        step=bad,
                    )
                self.assertIn("Grid step must be an integer of at least 10 pixels", str(cm.exception))

    def test_create_preview_rejects_non_integer_max_width(self):
        for bad in (None, "1400", 1400.0, True, False, [], {}, object()):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError) as cm:
                    calibrate_shooter_panel.create_preview(
                        source="synthetic.png",
                        output="out.png",
                        max_width=bad,
                    )
                self.assertIn("Preview width must be an integer", str(cm.exception))

    def test_create_preview_rejects_small_max_width(self):
        for bad in (0, 100, 199, -1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as cm:
                    calibrate_shooter_panel.create_preview(
                        source="synthetic.png",
                        output="out.png",
                        max_width=bad,
                    )
                self.assertIn("Preview width must be an integer of at least 200 pixels", str(cm.exception))

    def test_create_preview_rejects_non_path_source(self):
        for bad in (None, 1, 1.5, True, False, [], {}, object(), b"bytes"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError) as cm:
                    calibrate_shooter_panel.create_preview(
                        source=bad,
                        output="out.png",
                    )
                self.assertIn("source must be a string or Path", str(cm.exception))

    def test_create_preview_rejects_non_path_output(self):
        for bad in (None, 1, 1.5, True, False, [], {}, object(), b"bytes"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError) as cm:
                    calibrate_shooter_panel.create_preview(
                        source="synthetic.png",
                        output=bad,
                    )
                self.assertIn("output must be a string or Path", str(cm.exception))

    def test_empty_string_source_passes_type_check(self):
        # Empty string is a valid str; the call should pass the type check
        # and fail later on filesystem (FileNotFound).
        with self.assertRaises(Exception) as cm:
            calibrate_shooter_panel.create_preview(source="", output="out.png")
        self.assertNotIsInstance(cm.exception, TypeError)
        self.assertNotIsInstance(cm.exception, ValueError)

    def test_path_object_source_passes_type_check(self):
        with self.assertRaises(Exception) as cm:
            calibrate_shooter_panel.create_preview(
                source=Path("nonexistent.png"),
                output="out.png",
            )
        self.assertNotIsInstance(cm.exception, TypeError)
        self.assertNotIsInstance(cm.exception, ValueError)

    def test_early_rejects_do_not_enable_gameplay(self):
        # Confirm safety constants remain off even after failed calls.
        from command_dispatcher import TAP_ENABLED
        self.assertFalse(TAP_ENABLED)
        with self.assertRaises(TypeError):
            calibrate_shooter_panel.create_preview(source=None, output="out.png")
        self.assertFalse(TAP_ENABLED)
        # Also confirm the module itself has no gameplay enablement.
        self.assertFalse(getattr(calibrate_shooter_panel, "GAME_TAPS_ENABLED", False))


if __name__ == "__main__":
    unittest.main()
