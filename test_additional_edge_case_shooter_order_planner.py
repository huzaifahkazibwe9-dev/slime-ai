#!/usr/bin/env python3
"""Additional edge-case regressions for shooter_order_planner.

Fail-closed TypeError/ValueError on non-list shooters/board, non-dict
shooters, empty/whitespace IDs and group_ids, non-int/bool or non-positive
conveyor_capacity, and capacity exceeded. Pure synthetic valid path leaves
inputs unmutated. Offline/advisory only. No private fixtures. No gameplay
taps enabled. GAME_TAPS_ENABLED remains False.
"""

import copy
import unittest

from shooter_order_planner import plan_orders, prepare_groups
import main


def _minimal_shooter(sid="s1", colour="cyan", ammo=1, direction="top_down", lane=0, group_id=None):
    s = {
        "id": sid,
        "direction": direction,
        "lane": lane,
        "colour": colour,
        "ammo": ammo,
    }
    if group_id is not None:
        s["group_id"] = group_id
    return s


class ShooterOrderPlannerAdditionalEdgeCases(unittest.TestCase):
    def test_prepare_groups_non_list_raises(self):
        for bad in (None, {}, "shooters", 1, True, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    prepare_groups(bad)
                self.assertIn("list", str(cm.exception).lower())

    def test_prepare_groups_empty_raises(self):
        with self.assertRaises(ValueError) as cm:
            prepare_groups([])
        self.assertIn("non-empty", str(cm.exception).lower())

    def test_prepare_groups_non_dict_shooter_raises(self):
        for bad in (None, [], "shooter", 1, True, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    prepare_groups([bad])

    def test_prepare_groups_whitespace_or_empty_id_raises(self):
        for bad_id in ("", "   ", "\t"):
            with self.subTest(bad_id=repr(bad_id)):
                shooter = _minimal_shooter(sid=bad_id if bad_id is not None else "")
                with self.assertRaises(ValueError) as cm:
                    prepare_groups([shooter])
                self.assertIn("Shooter IDs", str(cm.exception))

    def test_prepare_groups_whitespace_group_id_raises(self):
        for bad_gid in ("", "   ", "\t"):
            with self.subTest(bad_gid=repr(bad_gid)):
                shooter = _minimal_shooter(group_id=bad_gid)
                with self.assertRaises(ValueError) as cm:
                    prepare_groups([shooter])
                self.assertIn("Group IDs", str(cm.exception))

    def test_prepare_groups_bool_or_non_int_capacity_raises(self):
        shooter = _minimal_shooter()
        for bad in (True, False, 1.5, "5", None, [], {}, object()):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError) as cm:
                    prepare_groups([shooter], conveyor_capacity=bad)
                self.assertIn("positive integer", str(cm.exception).lower())

    def test_prepare_groups_non_positive_capacity_raises(self):
        shooter = _minimal_shooter()
        for bad in (0, -1, -5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as cm:
                    prepare_groups([shooter], conveyor_capacity=bad)
                self.assertIn("positive", str(cm.exception).lower())

    def test_plan_orders_non_list_board_raises(self):
        shooters = [_minimal_shooter()]
        for bad in (None, {}, "board", 1, True, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    plan_orders(bad, shooters)
                self.assertIn("list", str(cm.exception).lower())

    def test_plan_orders_non_list_shooters_raises(self):
        board = [["cyan"]]
        for bad in (None, {}, "shooters", 1, True, object()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError) as cm:
                    plan_orders(board, bad)
                self.assertIn("list", str(cm.exception).lower())

    def test_plan_orders_capacity_exceeded_raises(self):
        shooters = [_minimal_shooter(sid=f"s{i}") for i in range(6)]
        board = [["cyan"]] * 3
        with self.assertRaises(ValueError) as cm:
            plan_orders(board, shooters, conveyor_capacity=5)
        self.assertIn("exceed", str(cm.exception).lower())

    def test_valid_synthetic_path_unmutated_and_advisory(self):
        board = [["cyan"], ["white"]]
        original_board = copy.deepcopy(board)
        shooters = [
            _minimal_shooter("s1", "cyan"),
            _minimal_shooter("s2", "white"),
        ]
        original_shooters = copy.deepcopy(shooters)

        plan = plan_orders(board, shooters)

        self.assertEqual(board, original_board)
        self.assertEqual(shooters, original_shooters)
        self.assertIsInstance(plan, dict)
        self.assertIn("best_result", plan)
        self.assertGreaterEqual(plan.get("orders_evaluated", 0), 1)
        # Confirm no live execution claims are introduced by the planner.
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_game_taps_remain_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
