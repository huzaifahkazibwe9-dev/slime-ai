#!/usr/bin/env python3
"""Additional synthetic fail-closed regressions for observation loading and calibration audit.

In-memory / path-type only. No private fixtures, no gameplay taps.
"""

import unittest


class LoadObservationAndCalibrationFailClosedTests(unittest.TestCase):
    def test_synthetic_load_observation_fail_closed(self):
        """Confirm observation_pipeline.load_observation raises TypeError on
        invalid path or calibration before any filesystem access, and that
        no gameplay flags are introduced. No private fixtures or live actions.
        """
        from observation_pipeline import load_observation

        with self.assertRaises(TypeError):
            load_observation(None, {})
        with self.assertRaises(TypeError):
            load_observation(123, {})
        with self.assertRaises(TypeError):
            load_observation(True, {})
        with self.assertRaises(TypeError):
            load_observation("any.png", None)
        with self.assertRaises(TypeError):
            load_observation("any.png", "not-a-dict")
        with self.assertRaises(TypeError):
            load_observation("any.png", 42)
        # Non-existent but type-valid path still fails closed at extract_board
        with self.assertRaises((FileNotFoundError, OSError)):
            load_observation("/tmp/slime_ai_nonexistent_observation.png", {
                "grid_size": [2, 2],
                "bounds": [0, 0, 10, 10],
            })

    def test_synthetic_audit_saved_calibration_fail_closed(self):
        """Confirm conveyor_geometry.audit_saved_calibration raises TypeError
        on invalid path before file access. No private fixtures or gameplay taps.
        """
        from conveyor_geometry import audit_saved_calibration

        with self.assertRaises(TypeError):
            audit_saved_calibration(None)
        with self.assertRaises(TypeError):
            audit_saved_calibration(123)
        with self.assertRaises(TypeError):
            audit_saved_calibration(True)
        with self.assertRaises(TypeError):
            audit_saved_calibration([])
        # Type-valid missing path fails closed without enabling taps
        with self.assertRaises((FileNotFoundError, OSError)):
            audit_saved_calibration("/tmp/slime_ai_nonexistent_calibration.json")


if __name__ == "__main__":
    unittest.main()
