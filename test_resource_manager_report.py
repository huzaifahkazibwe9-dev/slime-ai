import unittest
from resource_manager import ResourceManager, set_mode_report, Mode


class SetModeReportTests(unittest.TestCase):
    def test_valid_analyse_success(self):
        manager = ResourceManager()
        report = set_mode_report(manager, "ANALYSE")
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["mode"], "ANALYSE")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertEqual(manager.mode, Mode.ANALYSE)

    def test_valid_idle_success(self):
        manager = ResourceManager()
        manager.set_mode("ANALYSE")
        report = set_mode_report(manager, "IDLE")
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["mode"], "IDLE")
        self.assertFalse(report["game_taps_enabled"])

    def test_invalid_manager_type(self):
        report = set_mode_report("not a manager", "ANALYSE")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("ResourceManager", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_non_string_mode_type_error(self):
        manager = ResourceManager()
        report = set_mode_report(manager, 42)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(manager.mode, Mode.IDLE)  # no mutation on error

    def test_unknown_mode_value_error(self):
        manager = ResourceManager()
        report = set_mode_report(manager, "UNKNOWN")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Unknown", report["error"])
        self.assertFalse(report["gameplay_verified"])
        self.assertEqual(manager.mode, Mode.IDLE)

    def test_play_permission_error(self):
        manager = ResourceManager()
        report = set_mode_report(manager, "PLAY")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("taps are disabled", report["error"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertEqual(manager.mode, Mode.IDLE)

    def test_paused_runtime_error(self):
        manager = ResourceManager()
        manager.pause()
        report = set_mode_report(manager, "ANALYSE")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("Resume to IDLE", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_on_error_and_success(self):
        manager = ResourceManager()
        ok_report = set_mode_report(manager, "LEARN")
        bad_report = set_mode_report(manager, None)
        for report in (ok_report, bad_report):
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_no_mode_argument_mutation(self):
        manager = ResourceManager()
        mode = "analyse"
        snapshot = mode
        report = set_mode_report(manager, mode)
        self.assertTrue(report["ok"])
        self.assertEqual(mode, snapshot)

    def test_underlying_contract_unchanged(self):
        manager = ResourceManager()
        status = manager.set_mode("ANALYSE")
        self.assertEqual(status["mode"], "ANALYSE")
        self.assertIsInstance(status, dict)


if __name__ == "__main__":
    unittest.main()
