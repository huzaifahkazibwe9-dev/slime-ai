import unittest

from firing_observation import validate_observation, validate_observation_report


class TestFiringObservationValidateReport(unittest.TestCase):
    def test_valid_observation_report(self):
        report = validate_observation_report(
            "bottom_1", "up", [10, 20], 40, 39, True
        )
        self.assertTrue(report["ok"])
        self.assertIn("consistent", report["message"].lower())
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_invalid_direction_report(self):
        report = validate_observation_report(
            "bottom_1", "down", [10, 20], 40, 39, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("direction", report["message"].lower())
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_unconfirmed_observation_report(self):
        report = validate_observation_report(
            "bottom_1", "up", [10, 20], 40, 39, False
        )
        self.assertFalse(report["ok"])
        self.assertIn("direct", report["message"].lower())
        self.assertIs(report["game_taps_enabled"], False)

    def test_type_error_surfaced_as_report(self):
        report = validate_observation_report(
            "", "up", [10, 20], 40, 39, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("position_id", report["message"])
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_bool_ammo_type_error_report(self):
        report = validate_observation_report(
            "bottom_1", "up", [10, 20], True, 39, True
        )
        self.assertFalse(report["ok"])
        self.assertIn("integer", report["message"].lower())
        self.assertIs(report["game_taps_enabled"], False)

    def test_flags_always_present(self):
        for args in (
            ("bottom_1", "up", [10, 20], 40, 39, True),
            ("bottom_1", "down", [10, 20], 40, 39, True),
            ("", "up", [10, 20], 40, 39, True),
        ):
            report = validate_observation_report(*args)
            for key in (
                "game_taps_enabled",
                "live_execution_allowed",
                "gameplay_verified",
            ):
                self.assertIn(key, report)
                self.assertIs(report[key], False)

    def test_underlying_contract_unchanged(self):
        # Existing (valid, message) tuple contract must remain intact.
        valid, message = validate_observation(
            "bottom_1", "up", [10, 20], 40, 39, True
        )
        self.assertTrue(valid)
        self.assertIsInstance(message, str)


if __name__ == "__main__":
    unittest.main()
