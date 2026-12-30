import unittest
from copy import deepcopy

from game_state import GameState
from powerups import PowerUpInventory
from powerup_planner import evaluate_powerup_candidates, score_powerup_candidates


class PowerUpPlannerTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState(board=[
            ["red", "red", "blue"],
            ["red", None, "green"],
            ["blue", "blue", "blue"],
        ])
        self.inventory = PowerUpInventory(
            gold=100,
            prices={name: 10 for name in (
                "extra_tray", "magic_glove", "angel_slime", "dragon_roar"
            )},
            charges={name: 1 for name in (
                "extra_tray", "magic_glove", "angel_slime", "dragon_roar"
            )},
        )


    def test_scoring_separates_owned_use_from_new_purchase(self):
        inventory = PowerUpInventory(
            gold=20, prices={"dragon_roar": 10}, charges={"dragon_roar": 1}
        )
        candidates = evaluate_powerup_candidates(self.state, inventory)
        scored = score_powerup_candidates(self.state, inventory, candidates)
        dragon = [x for x in scored["candidates"] if x["name"] == "dragon_roar"]
        self.assertTrue(dragon)
        self.assertIsNotNone(dragon[0]["use_score"])
        self.assertIsNone(dragon[0]["purchase_score"])
        self.assertEqual(scored["ranking_basis"], "transparent_heuristic_not_win_probability")

    def test_scoring_penalizes_expensive_purchase_and_unknown_stock(self):
        inventory = PowerUpInventory(
            gold=100, prices={"dragon_roar": 90}, charges={"dragon_roar": 0}
        )
        candidates = evaluate_powerup_candidates(self.state, inventory)
        scored = score_powerup_candidates(self.state, inventory, candidates)
        dragon = [x for x in scored["candidates"] if x["name"] == "dragon_roar"]
        self.assertTrue(dragon)
        self.assertIsNone(dragon[0]["use_score"])
        self.assertLess(dragon[0]["purchase_score"], 1.0)

    def test_scoring_rejects_invalid_weights(self):
        candidates = evaluate_powerup_candidates(self.state, self.inventory)
        scored = score_powerup_candidates(
            self.state, self.inventory, candidates, purchase_cost_weight=True
        )
        self.assertFalse(scored["eligible"])

    def test_colour_powerups_rank_by_observed_board_impact(self):
        result = evaluate_powerup_candidates(self.state, self.inventory)
        dragon = [x for x in result["candidates"] if x["name"] == "dragon_roar"]
        self.assertEqual(dragon[0]["target"], "blue")
        self.assertEqual(dragon[0]["estimated_board_pixels_affected"], 4)

    def test_magic_glove_accepts_only_explicit_unseen_circle_observation(self):
        result = evaluate_powerup_candidates(
            self.state, self.inventory,
            hidden_board_circles=[
                {"row": 7, "column": 2, "colour": "red", "visibility": "unseen"},
                {"row": 1, "column": 1, "colour": "green", "visibility": "visible"},
                {"row": 2, "column": 1, "visibility": "unseen"},
            ],
        )
        glove = [x for x in result["candidates"] if x["name"] == "magic_glove"]
        self.assertEqual(len(glove), 1)
        self.assertEqual(glove[0]["target"]["row"], 7)

    def test_extra_tray_requires_observed_increment_and_low_headroom(self):
        result = evaluate_powerup_candidates(
            self.state, self.inventory, observed_extra_slots=2
        )
        self.assertFalse(any(x["name"] == "extra_tray" for x in result["candidates"]))

    def test_planner_does_not_mutate_state_or_inventory(self):
        state_before = deepcopy(self.state)
        inventory_before = deepcopy(self.inventory)
        evaluate_powerup_candidates(
            self.state, self.inventory,
            hidden_board_circles=[
                {"row": 4, "column": 3, "colour": "blue", "visibility": "unseen"}
            ],
            observed_extra_slots=2,
        )
        self.assertEqual(self.state, state_before)
        self.assertEqual(self.inventory, inventory_before)

    def test_unknown_prices_keep_candidates_but_mark_affordability_unknown(self):
        inventory = PowerUpInventory(charges={"dragon_roar": 1})
        result = evaluate_powerup_candidates(self.state, inventory)
        dragon = [x for x in result["candidates"] if x["name"] == "dragon_roar"]
        self.assertTrue(dragon)
        self.assertIsNone(dragon[0]["purchase_eligibility"])

    def test_zero_charges_with_affordable_price_is_purchase_only(self):
        inventory = PowerUpInventory(gold=100, prices={"dragon_roar": 1}, charges={"dragon_roar": 0})
        result = evaluate_powerup_candidates(self.state, inventory)
        dragon = [x for x in result["candidates"] if x["name"] == "dragon_roar"]
        self.assertTrue(dragon)
        self.assertFalse(dragon[0]["use_eligibility"])
        self.assertTrue(dragon[0]["purchase_recommendation_eligibility"])
        self.assertEqual(dragon[0]["decision_status"], "PURCHASE_POSSIBLE")

    def test_owned_charge_remains_usable_when_new_purchase_is_unaffordable(self):
        inventory = PowerUpInventory(gold=0, prices={"dragon_roar": 50}, charges={"dragon_roar": 1})
        result = evaluate_powerup_candidates(self.state, inventory)
        dragon = [x for x in result["candidates"] if x["name"] == "dragon_roar"]
        self.assertTrue(dragon)
        self.assertTrue(dragon[0]["use_eligibility"])
        self.assertFalse(dragon[0]["purchase_eligibility"])
        self.assertEqual(dragon[0]["decision_status"], "READY_TO_USE")

    def test_unknown_charge_is_not_marked_ready_to_use(self):
        inventory = PowerUpInventory(gold=100, prices={"dragon_roar": 1})
        result = evaluate_powerup_candidates(self.state, inventory)
        dragon = [x for x in result["candidates"] if x["name"] == "dragon_roar"]
        self.assertTrue(dragon)
        self.assertIsNone(dragon[0]["use_eligibility"])
        self.assertEqual(dragon[0]["decision_status"], "RESOURCE_STATE_UNCERTAIN")




class PowerUpPlannerColourValidationTests(unittest.TestCase):
    def setUp(self):
        self.inventory = PowerUpInventory(
            gold=100,
            prices={name: 10 for name in (
                "extra_tray", "magic_glove", "angel_slime", "dragon_roar"
            )},
            charges={name: 1 for name in (
                "extra_tray", "magic_glove", "angel_slime", "dragon_roar"
            )},
        )

    def test_invalid_non_string_colour_rejected(self):
        state = GameState(board=[[123]])
        with self.assertRaises(TypeError) as cm:
            evaluate_powerup_candidates(state, self.inventory)
        self.assertIn("Invalid colour type", str(cm.exception))

    def test_boolean_colour_rejected(self):
        state = GameState(board=[[True]])
        with self.assertRaises(TypeError) as cm:
            evaluate_powerup_candidates(state, self.inventory)
        self.assertIn("Invalid colour type", str(cm.exception))

    def test_empty_string_colour_rejected(self):
        state = GameState(board=[[""]])
        with self.assertRaises(ValueError) as cm:
            evaluate_powerup_candidates(state, self.inventory)
        self.assertIn("Invalid colour label", str(cm.exception))

    def test_whitespace_only_colour_rejected(self):
        state = GameState(board=[["   "]])
        with self.assertRaises(ValueError) as cm:
            evaluate_powerup_candidates(state, self.inventory)
        self.assertIn("Invalid colour label", str(cm.exception))

    def test_none_empty_cell_accepted(self):
        state = GameState(board=[[None, "red"], [None, None]])
        result = evaluate_powerup_candidates(state, self.inventory)
        # Should not raise; None cells are ignored for counting.
        self.assertIsInstance(result, dict)

    def test_internal_whitespace_label_accepted(self):
        state = GameState(board=[["red blue"]])
        result = evaluate_powerup_candidates(state, self.inventory)
        self.assertIsInstance(result, dict)



    def test_multi_type_regression_for_board_and_colours(self):
        # Non-list board is now rejected at GameState construction
        with self.assertRaises(TypeError) as cm:
            GameState(board="not-a-list")
        self.assertIn("board must be a list", str(cm.exception))
        # Non-list row is now rejected at GameState construction
        with self.assertRaises(TypeError) as cm:
            GameState(board=["not-a-row"])
        self.assertIn("must be a list", str(cm.exception))
        # Multiple invalid colour types still rejected by the planner
        for bad in (123, 3.14, True, False, b"red", ["red"], {"c": "red"}):
            state = GameState(board=[[bad]])
            with self.assertRaises(TypeError) as cm:
                evaluate_powerup_candidates(state, self.inventory)
            self.assertIn("Invalid colour type", str(cm.exception))

class PowerUpPlannerTypeHardeningTests(unittest.TestCase):
    def setUp(self):
        self.inventory = PowerUpInventory(
            gold=100,
            prices={name: 10 for name in (
                "extra_tray", "magic_glove", "angel_slime", "dragon_roar"
            )},
            charges={name: 1 for name in (
                "extra_tray", "magic_glove", "angel_slime", "dragon_roar"
            )},
        )
        self.valid_state = GameState(board=[["red"]])
        self.valid_result = {"eligible": True, "candidates": []}

    def test_evaluate_rejects_non_gamestate(self):
        with self.assertRaises(TypeError) as cm:
            evaluate_powerup_candidates(None, self.inventory)
        self.assertIn("Expected a GameState", str(cm.exception))
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates({}, self.inventory)
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates("board", self.inventory)

    def test_score_rejects_non_gamestate(self):
        with self.assertRaises(TypeError) as cm:
            score_powerup_candidates(None, self.inventory, self.valid_result)
        self.assertIn("Expected a GameState", str(cm.exception))
        with self.assertRaises(TypeError):
            score_powerup_candidates(object(), self.inventory, self.valid_result)





class PowerUpPlannerAdditionalEdgeCaseTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState(board=[["red", "blue"], ["red", None]])
        self.inventory = PowerUpInventory(
            gold=50,
            prices={"dragon_roar": 10, "extra_tray": 20},
            charges={"dragon_roar": 1},
        )
        self.valid_result = {
            "eligible": True,
            "candidates": [{
                "name": "dragon_roar",
                "estimated_board_pixels_affected": 2,
                "use_eligibility": True,
                "purchase_recommendation_eligibility": False,
                "charge_count": 1,
                "details": {},
            }],
        }

    def test_score_rejects_non_dict_result(self):
        for bad in (None, [], "report", 42, True):
            result = score_powerup_candidates(self.state, self.inventory, bad)
            self.assertFalse(result["eligible"])
            self.assertEqual(result["reason"], "INVALID_CANDIDATE_REPORT")

    def test_score_rejects_ineligible_result(self):
        result = score_powerup_candidates(
            self.state, self.inventory, {"eligible": False, "candidates": []}
        )
        self.assertFalse(result["eligible"])
        self.assertEqual(result["reason"], "INVALID_CANDIDATE_REPORT")

    def test_score_rejects_invalid_weights(self):
        for bad_weight in (-0.1, True, "0.2", None):
            result = score_powerup_candidates(
                self.state, self.inventory, self.valid_result,
                purchase_cost_weight=bad_weight,
            )
            self.assertFalse(result["eligible"])
            self.assertEqual(result["reason"], "INVALID_SCORING_WEIGHTS")

    def test_score_and_evaluate_do_not_mutate_inputs(self):
        original_board = [row[:] for row in self.state.board]
        original_gold = self.inventory.gold
        original_result = dict(self.valid_result)
        score_powerup_candidates(self.state, self.inventory, self.valid_result)
        evaluate_powerup_candidates(self.state, self.inventory)
        self.assertEqual(self.state.board, original_board)
        self.assertEqual(self.inventory.gold, original_gold)
        self.assertEqual(self.valid_result, original_result)

    def test_evaluate_rejects_non_inventory(self):
        for bad in ({}, "inv", 42, None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    evaluate_powerup_candidates(self.state, bad)

    def test_safety_flags_remain_false(self):
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)
        scored = score_powerup_candidates(self.state, self.inventory, self.valid_result)
        evaluated = evaluate_powerup_candidates(self.state, self.inventory)
        for report in (scored, evaluated):
            if isinstance(report, dict):
                self.assertFalse(report.get("game_action_performed", False))
                self.assertFalse(report.get("gameplay_verified", True))
                self.assertFalse(report.get("game_taps_enabled", True))
                self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_non_list_hidden_circles_raises(self):
        with self.assertRaises(TypeError):
            evaluate_powerup_candidates(
                self.state, self.inventory, hidden_board_circles="not-a-list"
            )
        # Malformed items inside a list are still skipped (not raised)
        result2 = evaluate_powerup_candidates(
            self.state, self.inventory, hidden_board_circles=[None, "bad", {"incomplete": True}]
        )
        self.assertIsInstance(result2, dict)


if __name__ == "__main__":
    unittest.main()


class PowerUpPlannerReportTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState(board=[
            ["red", "red", "blue"],
            ["red", None, "green"],
            ["blue", "blue", "blue"],
        ])
        self.inventory = PowerUpInventory(
            gold=100,
            prices={name: 10 for name in (
                "extra_tray", "magic_glove", "angel_slime", "dragon_roar"
            )},
            charges={name: 1 for name in (
                "extra_tray", "magic_glove", "angel_slime", "dragon_roar"
            )},
        )

    def test_report_valid_synthetic_success(self):
        from powerup_planner import evaluate_powerup_candidates_report
        report = evaluate_powerup_candidates_report(self.state, self.inventory)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsNotNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertTrue(report["result"]["eligible"])

    def test_report_type_error_on_non_gamestate(self):
        from powerup_planner import evaluate_powerup_candidates_report
        report = evaluate_powerup_candidates_report("not-a-state", self.inventory)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_report_type_error_on_non_inventory(self):
        from powerup_planner import evaluate_powerup_candidates_report
        report = evaluate_powerup_candidates_report(self.state, "not-inventory")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("PowerUpInventory", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_report_type_error_on_bad_hidden_circles(self):
        from powerup_planner import evaluate_powerup_candidates_report
        report = evaluate_powerup_candidates_report(
            self.state, self.inventory, hidden_board_circles="not-a-list"
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("list", report["error"])

    def test_report_type_error_on_bad_extra_slots(self):
        from powerup_planner import evaluate_powerup_candidates_report
        report = evaluate_powerup_candidates_report(
            self.state, self.inventory, observed_extra_slots="not-int"
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("int", report["error"])

    def test_report_does_not_mutate_inputs(self):
        from powerup_planner import evaluate_powerup_candidates_report
        state_copy = deepcopy(self.state)
        inv_copy = deepcopy(self.inventory)
        report = evaluate_powerup_candidates_report(self.state, self.inventory)
        self.assertTrue(report["ok"])
        self.assertEqual(self.state.board, state_copy.board)
        self.assertEqual(self.inventory.gold, inv_copy.gold)
        # Error path also does not mutate
        report_err = evaluate_powerup_candidates_report("bad", self.inventory)
        self.assertFalse(report_err["ok"])
        self.assertEqual(self.inventory.gold, inv_copy.gold)

    def test_report_flags_present_on_error_and_success(self):
        from powerup_planner import evaluate_powerup_candidates_report
        success = evaluate_powerup_candidates_report(self.state, self.inventory)
        error = evaluate_powerup_candidates_report(None, None)
        for report in (success, error):
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])
