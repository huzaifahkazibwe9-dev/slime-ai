import unittest

from powerups import (
    POWER_UPS, PowerUpInventory, describe_power_up_use,
)


class PowerUpCatalogTests(unittest.TestCase):
    def test_four_buttons_keep_left_to_right_order_and_names(self):
        self.assertEqual(
            [(name, item["display_name"], item["button_index"])
             for name, item in POWER_UPS.items()],
            [
                ("extra_tray", "Extra Tray", 1),
                ("magic_glove", "Magic Glove", 2),
                ("angel_slime", "Angel Slime", 3),
                ("dragon_roar", "Dragon Roar", 4),
            ],
        )

    def test_unknown_gold_and_prices_are_not_guessed(self):
        inventory = PowerUpInventory()
        self.assertIsNone(inventory.can_afford("extra_tray"))
        self.assertEqual(
            inventory.purchase_plan("extra_tray")["reason"],
            "GOLD_OR_PRICE_UNOBSERVED",
        )

    def test_purchase_plan_never_spends_gold(self):
        inventory = PowerUpInventory(
            gold=100, prices={"extra_tray": 40}
        )
        before = inventory.gold
        plan = inventory.purchase_plan("extra_tray")
        self.assertTrue(plan["eligible"])
        self.assertFalse(plan["purchase_performed"])
        self.assertFalse(plan["live_execution_allowed"])
        self.assertFalse(plan["gameplay_verified"])
        self.assertFalse(plan["game_taps_enabled"])
        self.assertEqual(inventory.gold, before)

    def test_observed_level_reward_increases_gold(self):
        inventory = PowerUpInventory(gold=15)
        self.assertEqual(inventory.record_level_gold_reward(20), 35)

    def test_level_reward_requires_known_balance_and_exact_integer(self):
        with self.assertRaises(ValueError):
            PowerUpInventory().record_level_gold_reward(10)
        for bad_type in (True, 1.5, "10", None, []):
            with self.subTest(bad=bad_type):
                with self.assertRaises(TypeError):
                    PowerUpInventory(gold=5).record_level_gold_reward(bad_type)
        with self.assertRaises(ValueError):
            PowerUpInventory(gold=5).record_level_gold_reward(-1)

    def test_insufficient_gold_is_reported(self):
        inventory = PowerUpInventory(
            gold=10, prices={"dragon_roar": 25}
        )
        self.assertFalse(inventory.purchase_plan("dragon_roar")["eligible"])

    def test_magic_glove_can_target_unseen_board_circle(self):
        result = describe_power_up_use(
            "magic_glove", board_circle={"row": 8, "column": 4,
                                         "visibility": "unseen"}
        )
        self.assertTrue(result["eligible"])
        self.assertTrue(result["visibility_bypass"])
        self.assertFalse(result["game_action_performed"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["game_taps_enabled"])

    def test_angel_slime_requires_selected_circle_colour(self):
        self.assertIsNone(
            describe_power_up_use("angel_slime")["eligible"]
        )
        result = describe_power_up_use(
            "angel_slime", selected_colour="violet"
        )
        self.assertEqual(
            result["effect"], "clear_pixels_matching_selected_circle_colour"
        )
        self.assertFalse(result["game_action_performed"])

    def test_dragon_roar_clears_all_pixels_of_target_colour(self):
        result = describe_power_up_use(
            "dragon_roar", selected_colour="cyan"
        )
        self.assertEqual(
            result["effect"], "clear_all_pixels_of_selected_colour"
        )
        self.assertEqual(result["selected_colour"], "cyan")
        self.assertFalse(result["game_action_performed"])

    def test_extra_tray_requires_observed_slot_increment(self):
        self.assertIsNone(
            describe_power_up_use("extra_tray")["eligible"]
        )
        result = describe_power_up_use("extra_tray", extra_slots=2)
        self.assertEqual(result["slots_added"], 2)

    def test_resource_validation_rejects_boolean_counts(self):
        self.assertTrue(PowerUpInventory(gold=True).validate())
        self.assertTrue(PowerUpInventory(
            gold=10, prices={"magic_glove": True}
        ).validate())
        self.assertTrue(PowerUpInventory(
            charges={"angel_slime": False}
        ).validate())



    def test_describe_power_up_use_rejects_non_string_name(self):
        for bad in (None, 1, True, 1.5, []):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    describe_power_up_use(bad)


    def test_can_afford_handles_non_string_and_unknown_names(self):
        inventory = PowerUpInventory(gold=100, prices={"extra_tray": 40})
        for bad in (None, 1, True, 1.5, [], {}):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    inventory.can_afford(bad)
        for unknown in ("", "unknown_power", "extra"):
            with self.subTest(unknown=unknown):
                self.assertIsNone(inventory.can_afford(unknown))

    def test_purchase_plan_unknown_and_invalid_state(self):
        inventory = PowerUpInventory(gold=100, prices={"extra_tray": 40})
        for bad in (None, 1, True, [], {}):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    inventory.purchase_plan(bad)
        self.assertEqual(
            inventory.purchase_plan("unknown")["reason"], "UNKNOWN_POWER_UP"
        )
        self.assertEqual(
            inventory.purchase_plan("")["reason"], "UNKNOWN_POWER_UP"
        )
        bad_inv = PowerUpInventory(gold=-1, prices={"extra_tray": 40})
        self.assertEqual(
            bad_inv.purchase_plan("extra_tray")["reason"], "INVALID_RESOURCE_STATE"
        )
        bad_price = PowerUpInventory(gold=100, prices={"extra_tray": -10})
        self.assertEqual(
            bad_price.purchase_plan("extra_tray")["reason"], "INVALID_RESOURCE_STATE"
        )

    def test_describe_power_up_use_empty_and_unknown_names(self):
        for bad in ("", "unknown", "extra"):
            with self.subTest(bad=bad):
                result = describe_power_up_use(bad)
                self.assertFalse(result["eligible"])
                self.assertEqual(result["reason"], "UNKNOWN_POWER_UP")

    def test_extra_tray_rejects_non_positive_integer_slots(self):
        for bad_slots in (0, -1, True, 1.5, None, "2"):
            with self.subTest(slots=bad_slots):
                result = describe_power_up_use("extra_tray", extra_slots=bad_slots)
                self.assertIsNone(result["eligible"])
                self.assertEqual(result["reason"], "SLOT_INCREMENT_UNOBSERVED")

    def test_magic_glove_accepts_any_non_none_board_circle_without_action(self):
        for circle in ({}, {"row": 0}, "not_a_dict", 42, []):
            with self.subTest(circle=circle):
                result = describe_power_up_use("magic_glove", board_circle=circle)
                self.assertTrue(result["eligible"])
                self.assertFalse(result["game_action_performed"])
                self.assertEqual(result["board_circle"], circle)

    def test_validate_rejects_negative_and_bool_charges_and_slots(self):
        self.assertTrue(PowerUpInventory(charges={"extra_tray": -1}).validate())
        self.assertTrue(PowerUpInventory(charges={"magic_glove": True}).validate())
        self.assertTrue(PowerUpInventory(extra_tray_slots=-5).validate())
        self.assertTrue(PowerUpInventory(extra_tray_slots=True).validate())
        self.assertTrue(PowerUpInventory(prices={"angel_slime": -1}).validate())

    def test_no_gameplay_action_claimed_on_valid_use(self):
        result = describe_power_up_use("dragon_roar", selected_colour="red")
        self.assertTrue(result["eligible"])
        self.assertFalse(result.get("game_action_performed", True))
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
