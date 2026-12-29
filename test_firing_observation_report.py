#!/usr/bin/env python3
"""Unit tests for firing_observation.validate_observation_report.

Confirms the non-breaking report wrapper returns safety flags on valid,
invalid, and TypeError paths. Offline/advisory only.
GAME_TAPS_ENABLED remains False. No private fixtures required.
"""

import unittest

from firing_observation import validate_observation, validate_observation_report


class ValidateObservationReportTests(unittest.TestCase):
    def test_valid_observation_report_has_flags(self):
        report = validate_observation_report(
            "bottom_1", "up", [10, 20], 40, 39, True
        )
        self.assertIsInstance(report, dict)
        self.assertTrue(report["ok"])
        self.assertIn("consistent", report["message"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_invalid_direction_report_has_flags(self):
        report = validate_observation_report(
            "bottom_1", "down", [10, 20], 40, 39, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("differs", report["message"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_unconfirmed_observation_report_has_flags(self):
        report = validate_observation_report(
            "bottom_1", "up", [10, 20], 40, 39, False
        )
        self.assertFalse(report["ok"])
        self.assertIn("not confirmed", report["message"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_is_surfaced_as_ok_false(self):
        report = validate_observation_report(
            "", "up", [10, 20], 40, 39, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("position_id", report["message"])
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

        report = validate_observation_report(
            "bottom_1", "up", [10, 20], True, 39, True  # bool rejected
        )
        self.assertFalse(report["ok"])
        self.assertIn("integer", report["message"].lower())
        self.assertIs(report["game_taps_enabled"], False)

    def test_wrapper_matches_underlying_contract(self):
        valid, message = validate_observation(
            "left_1", "right", [5, 2], 10, 9, True
        )
        report = validate_observation_report(
            "left_1", "right", [5, 2], 10, 9, True
        )
        self.assertEqual(report["ok"], valid)
        self.assertEqual(report["message"], message)


if __name__ == "__main__":
    unittest.main()
