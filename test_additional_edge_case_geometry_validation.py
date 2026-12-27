#!/usr/bin/env python3
"""Additional edge-case regressions for geometry_validation.validate_calibration.

Fail-closed TypeError/ValueError on non-dict data, malformed image_size/board_grid
(wrong type/length, bool/non-integer/non-positive), non-list shooters, non-dict items,
empty/whitespace shooter ids, duplicate IDs, ID set mismatch, non-dict directions,
empty/whitespace segments, malformed centers (wrong length, bool/non-numeric),
out-of-bounds centers, direction mismatches, and unconfirmed calibration.
Pure synthetic valid path leaves input unmutated with actual_firing_verified=False
and gameplay_access_enabled=False. GAME_TAPS_ENABLED remains False.
Offline/advisory only. No private fixtures. No gameplay taps.
"""

import unittest
import copy

from geometry_validation import validate_calibration
import main


def _base_calibration():
    """Minimal synthetic calibration that passes all checks against EXPECTED."""
    return {
        "verified_by_user": True,
        "image_size": [1080, 2220],
        "board_grid": [35, 35],
        "directions": {
            "bottom": "up",
            "right": "left",
            "top": "down",
            "left": "right",
        },
        "shooters": [
            {"id": "bottom_1", "segment": "bottom", "center": [400, 1500]},
            {"id": "bottom_2", "segment": "bottom", "center": [535, 1500]},
            {"id": "right_1", "segment": "right", "center": [1000, 665]},
            {"id": "right_2", "segment": "right", "center": [1000, 805]},
            {"id": "top_1", "segment": "top", "center": [730, 300]},
            {"id": "top_2", "segment": "top", "center": [845, 300]},
            {"id": "left_1", "segment": "left", "center": [100, 470]},
            {"id": "left_2", "segment": "left", "center": [100, 610]},
        ],
    }


class AdditionalGeometryValidationEdgeCases(unittest.TestCase):
    def test_rejects_non_dict_calibration(self):
        for bad in (None, [], "str", 1, True, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    validate_calibration(bad)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_malformed_image_size_and_board_grid(self):
        data = _base_calibration()
        for bad in (None, "1080x2220", [1080], [1080, 2220, 1], True, 1080):
            with self.subTest(field="image_size", bad=bad):
                d = copy.deepcopy(data)
                d["image_size"] = bad
                with self.assertRaises((TypeError, ValueError)):
                    validate_calibration(d)
            with self.subTest(field="board_grid", bad=bad):
                d = copy.deepcopy(data)
                d["board_grid"] = bad
                with self.assertRaises((TypeError, ValueError)):
                    validate_calibration(d)

        # Bool and non-positive / non-integer values
        for bad_val in (True, False, -1, 0, 1.5, "35"):
            with self.subTest(bad_val=bad_val):
                d = copy.deepcopy(data)
                d["image_size"] = [1080, bad_val]
                with self.assertRaises((TypeError, ValueError)):
                    validate_calibration(d)
                d = copy.deepcopy(data)
                d["board_grid"] = [35, bad_val]
                with self.assertRaises((TypeError, ValueError)):
                    validate_calibration(d)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_malformed_shooters(self):
        data = _base_calibration()
        for bad in (None, {}, "list", 1, True):
            with self.subTest(bad=bad):
                d = copy.deepcopy(data)
                d["shooters"] = bad
                with self.assertRaises(TypeError):
                    validate_calibration(d)

        # Non-dict item
        d = copy.deepcopy(data)
        d["shooters"][0] = "not-a-dict"
        with self.assertRaises(TypeError):
            validate_calibration(d)

        # Empty / whitespace / non-str id
        for bad_id in ("", "   ", None, 1, True):
            with self.subTest(bad_id=bad_id):
                d = copy.deepcopy(data)
                d["shooters"][0]["id"] = bad_id
                with self.assertRaises(TypeError):
                    validate_calibration(d)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_duplicate_and_mismatched_ids(self):
        data = _base_calibration()
        d = copy.deepcopy(data)
        d["shooters"][1]["id"] = "bottom_1"
        with self.assertRaises(ValueError) as ctx:
            validate_calibration(d)
        self.assertIn("Duplicate", str(ctx.exception))

        d = copy.deepcopy(data)
        d["shooters"][0]["id"] = "unknown_id"
        with self.assertRaises(ValueError) as ctx:
            validate_calibration(d)
        self.assertIn("do not match expected", str(ctx.exception))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_malformed_directions_and_segments(self):
        data = _base_calibration()
        for bad in (None, [], "dict", 1):
            with self.subTest(bad=bad):
                d = copy.deepcopy(data)
                d["directions"] = bad
                with self.assertRaises(TypeError):
                    validate_calibration(d)

        for bad_seg in ("", "   ", None, 1, True):
            with self.subTest(bad_seg=bad_seg):
                d = copy.deepcopy(data)
                d["shooters"][0]["segment"] = bad_seg
                with self.assertRaises(TypeError):
                    validate_calibration(d)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_malformed_and_out_of_bounds_centers(self):
        data = _base_calibration()
        for bad in (None, [400], [400, 1500, 1], "400,1500", True):
            with self.subTest(bad=bad):
                d = copy.deepcopy(data)
                d["shooters"][0]["center"] = bad
                with self.assertRaises((TypeError, ValueError)):
                    validate_calibration(d)

        for bad_val in (True, False, -1, 1.5, "400"):
            with self.subTest(bad_val=bad_val):
                d = copy.deepcopy(data)
                d["shooters"][0]["center"] = [bad_val, 1500]
                with self.assertRaises((TypeError, ValueError)):
                    validate_calibration(d)

        # Out of bounds
        d = copy.deepcopy(data)
        d["shooters"][0]["center"] = [2000, 1500]  # x >= width
        with self.assertRaises(ValueError) as ctx:
            validate_calibration(d)
        self.assertIn("outside screenshot", str(ctx.exception))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_rejects_unconfirmed_calibration(self):
        data = _base_calibration()
        data["verified_by_user"] = False
        with self.assertRaises(ValueError):
            validate_calibration(data)
        del data["verified_by_user"]
        with self.assertRaises(ValueError):
            validate_calibration(data)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_pure_synthetic_valid_path_unmutated_no_verification_claims(self):
        data = _base_calibration()
        original = copy.deepcopy(data)
        report = validate_calibration(data)
        self.assertEqual(data, original)  # pure, unmutated
        self.assertEqual(report["shooters_checked"], 8)
        self.assertTrue(report["all_coordinate_checks_passed"])
        self.assertFalse(report["actual_firing_verified"])
        self.assertFalse(report["gameplay_access_enabled"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["game_taps_enabled"])
        for item in report["results"]:
            self.assertFalse(item["actual_firing_verified"])
            self.assertFalse(item["gameplay_access_enabled"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
