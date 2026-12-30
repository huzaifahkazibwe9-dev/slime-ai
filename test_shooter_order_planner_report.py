import unittest
import copy

from shooter_order_planner import plan_orders, plan_orders_report


class TestPlanOrdersReport(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "blue"],
            ["red", None],
        ]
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
            },
        ]

    def test_valid_synthetic_success(self):
        report = plan_orders_report(self.board, self.shooters)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("best_shooter_order", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_list_board(self):
        report = plan_orders_report("not a board", self.shooters)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("board must be", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_non_list_shooters(self):
        report = plan_orders_report(self.board, "not a list")
        self.assertFalse(report["ok"])
        self.assertIn("shooters must be a list", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_valueerror_empty_shooters(self):
        report = plan_orders_report(self.board, [])
        self.assertFalse(report["ok"])
        self.assertIn("non-empty", report["error"])

    def test_valueerror_bad_capacity(self):
        report = plan_orders_report(self.board, self.shooters, 0)
        self.assertFalse(report["ok"])
        self.assertIn("positive integer", report["error"])

    def test_valueerror_too_many_shooters(self):
        many = self.shooters + [
            {
                "id": f"s{i}",
                "colour": "red",
                "ammo": 1,
                "direction": "top_down",
                "lane": 0,
            }
            for i in range(3, 10)
        ]
        report = plan_orders_report(self.board, many, conveyor_capacity=2)
        self.assertFalse(report["ok"])
        self.assertIn("exceed conveyor capacity", report["error"])

    def test_flags_on_error_and_no_mutation(self):
        original_board = copy.deepcopy(self.board)
        original_shooters = copy.deepcopy(self.shooters)
        report = plan_orders_report(None, self.shooters)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertEqual(self.board, original_board)
        self.assertEqual(self.shooters, original_shooters)

    def test_capacity_default_success(self):
        report = plan_orders_report(self.board, self.shooters[:1])
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["shooters_planned"], 1)
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
