import unittest
import copy

from shooter_order_planner import prepare_groups, prepare_groups_report, score_result, score_result_report


class TestPrepareGroupsReport(unittest.TestCase):
    def setUp(self):
        self.shooters = [
            {
                "id": "s1",
                "colour": "red",
                "ammo": 2,
                "direction": "top_down",
                "lane": 0,
            },
            {
                "id": "s2",
                "colour": "blue",
                "ammo": 1,
                "direction": "top_down",
                "lane": 1,
                "group_id": "g1",
            },
        ]

    def test_success_singles_and_group(self):
        report = prepare_groups_report(self.shooters)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("__single__:s1", report["result"])
        self.assertIn("group:g1", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_contract_preserved(self):
        direct = prepare_groups(self.shooters)
        report = prepare_groups_report(self.shooters)
        self.assertEqual(report["result"], direct)

    def test_typeerror_non_list(self):
        report = prepare_groups_report("not a list")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("must be a list", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_valueerror_empty(self):
        report = prepare_groups_report([])
        self.assertFalse(report["ok"])
        self.assertIn("non-empty", report["error"])

    def test_valueerror_bad_capacity(self):
        report = prepare_groups_report(self.shooters, 0)
        self.assertFalse(report["ok"])
        self.assertIn("positive integer", report["error"])

    def test_no_mutation(self):
        original = copy.deepcopy(self.shooters)
        report = prepare_groups_report(self.shooters)
        self.assertTrue(report["ok"])
        self.assertEqual(self.shooters, original)

    def test_duplicate_id_fail_closed(self):
        bad = self.shooters + [dict(self.shooters[0])]
        report = prepare_groups_report(bad)
        self.assertFalse(report["ok"])
        self.assertIn("Duplicate", report["error"])


class TestScoreResultReport(unittest.TestCase):
    def setUp(self):
        self.valid_result = {
            "results": [
                {"status": "OK"},
                {"status": "BLOCKED_BY_DIFFERENT_COLOUR"},
            ],
            "total_pixels_removed": 10,
            "remaining_pixels": 5,
            "total_shots_used": 3,
        }

    def test_success(self):
        report = score_result_report(self.valid_result)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], tuple)
        self.assertEqual(len(report["result"]), 4)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_contract_preserved(self):
        direct = score_result(self.valid_result)
        report = score_result_report(self.valid_result)
        self.assertEqual(report["result"], direct)

    def test_keyerror_missing_fields(self):
        report = score_result_report({"results": []})
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsNotNone(report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_dict(self):
        report = score_result_report("not a dict")
        self.assertFalse(report["ok"])
        self.assertIsNotNone(report["error"])

    def test_no_mutation(self):
        original = copy.deepcopy(self.valid_result)
        report = score_result_report(self.valid_result)
        self.assertTrue(report["ok"])
        self.assertEqual(self.valid_result, original)

    def test_flags_always_false(self):
        report = score_result_report(None)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
