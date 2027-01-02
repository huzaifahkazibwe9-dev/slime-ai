import unittest
from resource_manager import (
    ResourceManager,
    Mode,
    pause_report,
    resume_report,
    stop_report,
    can_process_report,
    status_report,
)


class ResourceManagerLifecycleReportTests(unittest.TestCase):
    def test_pause_report_success(self):
        manager = ResourceManager()
        manager.set_mode("ANALYSE")
        report = pause_report(manager)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertEqual(report["result"]["mode"], "PAUSED")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertEqual(manager.mode, Mode.PAUSED)

    def test_resume_report_success(self):
        manager = ResourceManager()
        manager.pause()
        report = resume_report(manager)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["mode"], "IDLE")
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(manager.mode, Mode.IDLE)

    def test_stop_report_success(self):
        manager = ResourceManager()
        manager.set_mode("LEARN")
        report = stop_report(manager)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["mode"], "IDLE")
        self.assertFalse(report["live_execution_allowed"])
        self.assertEqual(manager.mode, Mode.IDLE)

    def test_invalid_manager_on_all(self):
        for fn in (pause_report, resume_report, stop_report, status_report):
            report = fn("not a manager")
            self.assertFalse(report["ok"])
            self.assertIsNone(report["result"])
            self.assertIn("ResourceManager", report["error"])
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_can_process_report_success_true(self):
        manager = ResourceManager()
        manager.set_mode("ANALYSE")
        report = can_process_report(manager, "ANALYSE")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_can_process_report_success_false(self):
        manager = ResourceManager()
        report = can_process_report(manager, "ANALYSE")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])
        self.assertFalse(report["game_taps_enabled"])

    def test_can_process_report_type_error(self):
        manager = ResourceManager()
        report = can_process_report(manager, 123)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_can_process_report_invalid_manager(self):
        report = can_process_report(None, "ANALYSE")
        self.assertFalse(report["ok"])
        self.assertIn("ResourceManager", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_can_process_report_no_task_mutation(self):
        manager = ResourceManager()
        task = "analyse"
        snapshot = task
        report = can_process_report(manager, task)
        self.assertTrue(report["ok"])
        self.assertEqual(task, snapshot)

    def test_status_report_success(self):
        manager = ResourceManager()
        manager.set_mode("ANALYSE")
        report = status_report(manager)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["mode"], "ANALYSE")
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_status_report_flags_consistent(self):
        manager = ResourceManager()
        report = status_report(manager)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["result"]["live_execution_allowed"])

    def test_underlying_contracts_unchanged(self):
        manager = ResourceManager()
        manager.set_mode("ANALYSE")
        paused = manager.pause()
        self.assertEqual(paused["mode"], "PAUSED")
        resumed = manager.resume()
        self.assertEqual(resumed["mode"], "IDLE")
        stopped = manager.stop()
        self.assertEqual(stopped["mode"], "IDLE")
        self.assertIsInstance(manager.can_process("ANALYSE"), bool)
        self.assertIsInstance(manager.status(), dict)

    def test_pause_blocks_can_process_via_report(self):
        manager = ResourceManager()
        manager.set_mode("ANALYSE")
        pause_report(manager)
        report = can_process_report(manager, "ANALYSE")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])


if __name__ == "__main__":
    unittest.main()
