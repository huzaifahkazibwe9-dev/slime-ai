import unittest
from multi_batch_planner import simulate_batch_schedule, simulate_batch_schedule_report
from conveyor_simulator import SimulatorConfig


class MultiBatchTests(unittest.TestCase):
    def test_next_batch_after_return(self):
        records = [
            {"id": "A", "group_id": "A", "ammo": 1},
            {"id": "B", "group_id": "B", "ammo": 1},
        ]
        r = simulate_batch_schedule(records, [
            {"groups": ["A"], "shots": {"A": 1}},
            {"groups": ["B"], "shots": {"B": 1}},
        ], config=SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4))
        self.assertTrue(r["schedule_valid"])
        self.assertEqual(r["batches_completed"], 2)
        self.assertEqual(r["returned_shooters"], ["A", "B"])
        self.assertEqual(r["storage_occupied"], 2)

    def test_active_shooter_blocks_next_batch(self):
        records = [
            {"id": "A", "group_id": "A", "ammo": 8},
            {"id": "B", "group_id": "B", "ammo": 1},
        ]
        r = simulate_batch_schedule(records, [
            {"groups": ["A"], "shots": {"A": 1}},
            {"groups": ["B"], "shots": {"B": 1}},
        ], config=SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4))
        self.assertFalse(r["schedule_valid"])
        self.assertEqual(r["batches_completed"], 1)
        self.assertEqual(r["batch_reports"][-1]["reason"],
                         "INSUFFICIENT_CONVEYOR_SPACE")

    def test_bonded_group_selected_together(self):
        records = [
            {"id": "A1", "group_id": "PAIR", "ammo": 1},
            {"id": "A2", "group_id": "PAIR", "ammo": 1},
        ]
        r = simulate_batch_schedule(records, [
            {"groups": ["PAIR"], "shots": {"A1": 1, "A2": 1}},
        ], config=SimulatorConfig(conveyor_capacity=2, ticks_per_lap=3))
        self.assertTrue(r["schedule_valid"])
        self.assertEqual(set(r["returned_shooters"]), {"A1", "A2"})

    def test_duplicate_group_rejected(self):
        r = simulate_batch_schedule(
            [{"id": "A", "group_id": "A", "ammo": 1}],
            [
                {"groups": ["A"], "shots": {"A": 1}},
                {"groups": ["A"], "shots": {"A": 0}},
            ],
        )
        self.assertFalse(r["schedule_valid"])
        self.assertEqual(r["batch_reports"][-1]["reason"],
                         "GROUP_SCHEDULED_MORE_THAN_ONCE")

    def test_full_storage_failure(self):
        r = simulate_batch_schedule(
            [{"id": "A", "group_id": "A", "ammo": 1}],
            [{"groups": ["A"], "shots": {"A": 1}}],
            storage_occupied=5,
            config=SimulatorConfig(storage_capacity=5, ticks_per_lap=2),
        )
        self.assertFalse(r["schedule_valid"])
        self.assertTrue(r["failed"])

    def test_multiple_reactivations_preflight_total_conveyor_capacity(self):
        records = [
            {"id": "A1", "group_id": "PAIR_A", "ammo": 0},
            {"id": "A2", "group_id": "PAIR_A", "ammo": 0},
            {"id": "B1", "group_id": "PAIR_B", "ammo": 0},
            {"id": "B2", "group_id": "PAIR_B", "ammo": 0},
            {"id": "C", "group_id": "C", "ammo": 1},
        ]
        r = simulate_batch_schedule(
            records,
            [
                {"groups": ["PAIR_A"], "shots": {"A1": 0, "A2": 0}},
                {"groups": ["PAIR_B"], "shots": {"B1": 0, "B2": 0}},
                {
                    "groups": ["C"],
                    "reactivate_groups": ["PAIR_A", "PAIR_B"],
                    "shots": {"C": 0},
                },
            ],
            config=SimulatorConfig(
                conveyor_capacity=4, storage_capacity=5, ticks_per_lap=1
            ),
            allow_storage_reactivation=True,
        )
        self.assertFalse(r["schedule_valid"])
        self.assertEqual(
            r["batch_reports"][-1]["reason"],
            "INSUFFICIENT_CONVEYOR_SPACE_FOR_BATCH_TRANSITION",
        )
        self.assertEqual(r["returned_shooters"], ["A1", "A2", "B1", "B2"])

    def test_reactivated_group_can_be_selected_in_same_batch(self):
        r = simulate_batch_schedule(
            [{"id": "A", "group_id": "A", "ammo": 0}],
            [
                {"groups": ["A"], "shots": {"A": 0}},
                {
                    "groups": ["A"],
                    "reactivate_groups": ["A"],
                    "shots": {"A": 0},
                },
            ],
            config=SimulatorConfig(ticks_per_lap=1),
            allow_storage_reactivation=True,
        )
        self.assertTrue(r["schedule_valid"])
        self.assertEqual(r["batches_completed"], 2)
        self.assertEqual(r["returned_shooters"], ["A"])

    def test_live_actions_disabled(self):
        r = simulate_batch_schedule(
            [{"id": "A", "group_id": "A", "ammo": 2}],
            [{"groups": ["A"], "shots": {"A": 1}}],
        )
        self.assertFalse(r["live_execution_allowed"])
        self.assertFalse(r["gameplay_actions_performed"])
        self.assertFalse(r["game_taps_enabled"])
        self.assertFalse(r["gameplay_verified"])



    def test_invalid_shooter_records_type_raises(self):
        with self.assertRaises(TypeError):
            simulate_batch_schedule("not-a-list", [])

    def test_invalid_shooter_record_item_raises(self):
        with self.assertRaises(TypeError):
            simulate_batch_schedule([{"id": "A"}, "not-dict"], [])

    def test_invalid_batches_type_raises(self):
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], "not-a-list")

    def test_invalid_batch_item_raises(self):
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [{"groups": []}, 123])

    def test_invalid_storage_occupied_raises(self):
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [], storage_occupied=-1)
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [], storage_occupied=True)
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [], storage_occupied=1.5)

    def test_invalid_allow_storage_reactivation_raises(self):
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [], allow_storage_reactivation=1)

    def test_invalid_config_raises(self):
        with self.assertRaises(TypeError):
            simulate_batch_schedule([], [], config="bad")

if __name__ == "__main__":
    unittest.main(verbosity=2)


class MultiBatchReportTests(unittest.TestCase):
    def test_report_valid_synthetic_success(self):
        records = [
            {"id": "A", "group_id": "A", "ammo": 1},
            {"id": "B", "group_id": "B", "ammo": 1},
        ]
        batches = [
            {"groups": ["A"], "shots": {"A": 1}},
            {"groups": ["B"], "shots": {"B": 1}},
        ]
        report = simulate_batch_schedule_report(
            records, batches,
            config=SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4),
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"]["schedule_valid"])
        self.assertEqual(report["result"]["batches_completed"], 2)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_report_type_error_on_bad_records(self):
        report = simulate_batch_schedule_report("not-a-list", [])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_report_type_error_on_bad_batches(self):
        report = simulate_batch_schedule_report([], "not-a-list")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_report_type_error_on_bad_storage(self):
        report = simulate_batch_schedule_report([], [], storage_occupied=-1)
        self.assertFalse(report["ok"])
        self.assertIn("non-negative", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_report_type_error_on_bad_config(self):
        report = simulate_batch_schedule_report([], [], config="bad")
        self.assertFalse(report["ok"])
        self.assertIn("SimulatorConfig", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_report_value_error_on_bad_id(self):
        report = simulate_batch_schedule_report([{"id": ""}], [])
        self.assertFalse(report["ok"])
        self.assertIn("non-empty", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_report_empty_inputs_success(self):
        report = simulate_batch_schedule_report([], [])
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"]["schedule_valid"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_report_no_input_mutation(self):
        records = [{"id": "A", "group_id": "A", "ammo": 1}]
        batches = [{"groups": ["A"], "shots": {"A": 1}}]
        original_records = [dict(r) for r in records]
        original_batches = [dict(b) for b in batches]
        report = simulate_batch_schedule_report("bad", batches)
        self.assertFalse(report["ok"])
        self.assertEqual(records, original_records)
        self.assertEqual(batches, original_batches)
        report = simulate_batch_schedule_report(records, "bad")
        self.assertFalse(report["ok"])
        self.assertEqual(records, original_records)
        self.assertEqual(batches, original_batches)

    def test_report_flags_on_success_and_error(self):
        good = simulate_batch_schedule_report([], [])
        bad = simulate_batch_schedule_report(None, None)
        for report in (good, bad):
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])
