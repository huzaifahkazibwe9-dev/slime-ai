import unittest
from conveyor_simulator import (
    create_simulator,
    select_group_report,
    record_shots_report,
    tick_report,
    reactivate_group_report,
    ConveyorSimulator,
)


class ConveyorSimulatorMethodReportTests(unittest.TestCase):
    def setUp(self):
        records = [
            {"id": "s1", "ammo": 2, "group_id": "g1"},
            {"id": "s2", "ammo": 1, "group_id": "g1"},
        ]
        self.sim = create_simulator(records, storage_occupied=0)

    def test_select_group_report_success(self):
        report = select_group_report(self.sim, "g1")
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertEqual(len(self.sim.active), 2)

    def test_select_group_report_typeerror(self):
        report = select_group_report(self.sim, 123)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty string", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_select_group_report_invalid_simulator(self):
        report = select_group_report("not-a-sim", "g1")
        self.assertFalse(report["ok"])
        self.assertIn("ConveyorSimulator", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_record_shots_report_success(self):
        select_group_report(self.sim, "g1")
        report = record_shots_report(self.sim, "s1", 1)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(self.sim._by_id["s1"].ammo, 1)

    def test_record_shots_report_typeerror(self):
        report = record_shots_report(self.sim, None, 1)
        self.assertFalse(report["ok"])
        self.assertIn("non-empty string", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_tick_report_success(self):
        select_group_report(self.sim, "g1")
        report = tick_report(self.sim, 1)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertEqual(self.sim.tick_count, 1)

    def test_tick_report_valueerror(self):
        report = tick_report(self.sim, -1)
        self.assertFalse(report["ok"])
        self.assertIn("non-negative integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_tick_report_invalid_simulator(self):
        report = tick_report(object(), 1)
        self.assertFalse(report["ok"])
        self.assertIn("ConveyorSimulator", report["error"])

    def test_reactivate_group_report_not_ready(self):
        report = reactivate_group_report(self.sim, "g1")
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_reactivate_group_report_typeerror(self):
        report = reactivate_group_report(self.sim, "")
        self.assertFalse(report["ok"])
        self.assertIn("non-empty string", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_safety_flags_always_false(self):
        for func, args in (
            (select_group_report, (self.sim, "g1")),
            (record_shots_report, (self.sim, "s1", 0)),
            (tick_report, (self.sim, 0)),
            (reactivate_group_report, (self.sim, "g1")),
        ):
            report = func(*args)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
