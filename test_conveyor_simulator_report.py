import unittest
from conveyor_simulator import create_simulator, create_simulator_report, SimulatorConfig, Shooter


class CreateSimulatorReportTests(unittest.TestCase):
    def test_valid_synthetic_records_succeed(self):
        records = [{"id": "s1", "ammo": 3, "group_id": "g1"}]
        report = create_simulator_report(records)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], type(create_simulator(records)))
        self.assertEqual(report["result"].shooters[0].shooter_id, "s1")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_list_records(self):
        report = create_simulator_report("not-a-list")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a list", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_dict_items(self):
        report = create_simulator_report([{"id": "s", "ammo": 1}, "bad"])
        self.assertFalse(report["ok"])
        self.assertIn("only dicts", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_bad_storage_occupied(self):
        records = [{"id": "s", "ammo": 1}]
        report = create_simulator_report(records, storage_occupied=-1)
        self.assertFalse(report["ok"])
        self.assertIn("non-negative integer", report["error"])
        self.assertFalse(report["game_taps_enabled"])

        report_bool = create_simulator_report(records, storage_occupied=True)
        self.assertFalse(report_bool["ok"])
        self.assertIn("non-negative integer", report_bool["error"])

    def test_typeerror_bad_config(self):
        records = [{"id": "s", "ammo": 1}]
        report = create_simulator_report(records, config="not-config")
        self.assertFalse(report["ok"])
        self.assertIn("SimulatorConfig", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_from_shooter_construction(self):
        records = [{"id": "s", "ammo": -5}]
        report = create_simulator_report(records)
        self.assertFalse(report["ok"])
        self.assertIn("Ammo cannot be negative", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_valueerror_duplicate_ids(self):
        records = [
            {"id": "s", "ammo": 1},
            {"id": "s", "ammo": 2},
        ]
        report = create_simulator_report(records)
        self.assertFalse(report["ok"])
        self.assertIn("unique", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_success_with_custom_config_and_storage(self):
        records = [{"id": "s1", "ammo": 1, "selected": True}]
        cfg = SimulatorConfig(conveyor_capacity=3, storage_capacity=4, ticks_per_lap=6)
        report = create_simulator_report(records, storage_occupied=1, config=cfg)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"].config.conveyor_capacity, 3)
        self.assertEqual(report["result"].storage_occupied, 1)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation_on_error(self):
        records = [{"id": "s", "ammo": 1}]
        original = [dict(r) for r in records]
        create_simulator_report("bad")
        self.assertEqual(records, original)
        create_simulator_report(records, storage_occupied=-1)
        self.assertEqual(records, original)

    def test_flags_present_on_success_and_error(self):
        ok_report = create_simulator_report([{"id": "s", "ammo": 1}])
        err_report = create_simulator_report(None)
        for r in (ok_report, err_report):
            self.assertIn("game_taps_enabled", r)
            self.assertIn("live_execution_allowed", r)
            self.assertIn("gameplay_verified", r)
            self.assertFalse(r["game_taps_enabled"])
            self.assertFalse(r["live_execution_allowed"])
            self.assertFalse(r["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
