"""Additional edge-case regressions for multi_batch_planner.simulate_batch_schedule.

Fail-closed TypeError/ValueError on malformed inputs. Pure synthetic valid
path leaves source records unmutated, sets advisory flags false, and never
claims gameplay verification or enables taps.
"""
import copy
import unittest

from conveyor_simulator import SimulatorConfig
from multi_batch_planner import simulate_batch_schedule
import main


class MultiBatchPlannerEdgeCaseTests(unittest.TestCase):
    def _valid_records(self):
        return [
            {"id": "A", "group_id": "A", "ammo": 1},
            {"id": "B", "group_id": "B", "ammo": 1},
        ]

    def test_rejects_non_list_shooter_records(self):
        for bad in (None, {"id": "A"}, "records", 42, True):
            with self.assertRaises(TypeError):
                simulate_batch_schedule(bad, [])

    def test_rejects_non_dict_shooter_record_items(self):
        for bad_item in (None, "A", 1, [], True):
            with self.assertRaises(TypeError):
                simulate_batch_schedule([bad_item], [])

    def test_rejects_missing_or_invalid_id(self):
        for bad_rec in (
            {},
            {"group_id": "A"},
            {"id": None},
            {"id": ""},
            {"id": "   "},
            {"id": 1},
            {"id": True},
            {"id": []},
        ):
            with self.assertRaises(ValueError):
                simulate_batch_schedule([bad_rec], [])

    def test_rejects_non_list_batches(self):
        records = self._valid_records()
        for bad in (None, {}, "batches", 1, True):
            with self.assertRaises(TypeError):
                simulate_batch_schedule(records, bad)

    def test_rejects_non_dict_batch_items(self):
        records = self._valid_records()
        for bad_item in (None, "batch", 1, [], True):
            with self.assertRaises(TypeError):
                simulate_batch_schedule(records, [bad_item])

    def test_rejects_bad_storage_occupied(self):
        records = self._valid_records()
        for bad in (None, "0", 1.5, -1, True, False, [], {}):
            with self.assertRaises(TypeError):
                simulate_batch_schedule(records, [], storage_occupied=bad)

    def test_rejects_non_bool_allow_storage_reactivation(self):
        records = self._valid_records()
        for bad in (1, "yes", None, [], 0):
            with self.assertRaises(TypeError):
                simulate_batch_schedule(records, [], allow_storage_reactivation=bad)

    def test_rejects_bad_config(self):
        records = self._valid_records()
        for bad in ("config", 1, {}, [], True):
            with self.assertRaises(TypeError):
                simulate_batch_schedule(records, [], config=bad)

    def test_valid_synthetic_path_is_advisory_and_unmutated(self):
        records = self._valid_records()
        original = copy.deepcopy(records)
        result = simulate_batch_schedule(
            records,
            [
                {"groups": ["A"], "shots": {"A": 1}},
                {"groups": ["B"], "shots": {"B": 1}},
            ],
            config=SimulatorConfig(conveyor_capacity=1, ticks_per_lap=4),
        )
        # Source records not mutated
        self.assertEqual(records, original)
        # Advisory / safety flags remain false
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result.get("timing_calibrated_to_game"))
        self.assertIn("limitations", result)
        self.assertFalse(main.GAME_TAPS_ENABLED)
        # Successful schedule still does not claim live completion
        self.assertTrue(result.get("schedule_valid"))


if __name__ == "__main__":
    unittest.main()
