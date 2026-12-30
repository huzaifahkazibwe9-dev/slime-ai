import unittest
from powerups import describe_power_up_use_report


class PowerUpsReportTests(unittest.TestCase):
    def test_valid_extra_tray(self):
        report = describe_power_up_use_report("extra_tray", extra_slots=2)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsNotNone(report["result"])
        self.assertTrue(report["result"]["eligible"])
        self.assertEqual(report["result"]["slots_added"], 2)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_magic_glove(self):
        circle = {"x": 5, "y": 10, "colour": "red"}
        report = describe_power_up_use_report("magic_glove", board_circle=circle)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"]["eligible"])
        self.assertEqual(report["result"]["board_circle"], circle)
        self.assertFalse(report["game_taps_enabled"])

    def test_valid_angel_slime(self):
        report = describe_power_up_use_report("angel_slime", selected_colour="blue")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"]["eligible"])
        self.assertEqual(report["result"]["selected_colour"], "blue")
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_non_string_name(self):
        report = describe_power_up_use_report(123)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a string", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_bad_selected_colour(self):
        report = describe_power_up_use_report("dragon_roar", selected_colour=99)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a string", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_unknown_power_up(self):
        report = describe_power_up_use_report("unknown_up")
        self.assertTrue(report["ok"])  # underlying returns dict, no exception
        self.assertFalse(report["result"]["eligible"])
        self.assertEqual(report["result"]["reason"], "UNKNOWN_POWER_UP")
        self.assertFalse(report["gameplay_verified"])

    def test_unobserved_slots(self):
        report = describe_power_up_use_report("extra_tray", extra_slots=None)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["result"]["eligible"])
        self.assertEqual(report["result"]["reason"], "SLOT_INCREMENT_UNOBSERVED")

    def test_no_input_mutation(self):
        circle = {"x": 1, "y": 2}
        original = dict(circle)
        describe_power_up_use_report("magic_glove", board_circle=circle)
        self.assertEqual(circle, original)

    def test_safety_flags_on_error(self):
        report = describe_power_up_use_report(None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
