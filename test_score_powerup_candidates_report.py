"""Synthetic offline unit tests for powerup_planner.score_powerup_candidates_report.

Offline/advisory only. No private fixtures. Safety flags remain explicitly False.
"""

import unittest
from copy import deepcopy

from game_state import GameState
from powerups import PowerUpInventory
from powerup_planner import (
    evaluate_powerup_candidates,
    score_powerup_candidates,
    score_powerup_candidates_report,
)


class ScorePowerupCandidatesReportTests(unittest.TestCase):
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
        self.candidates = evaluate_powerup_candidates(self.state, self.inventory)

    def test_successful_scoring_returns_ok_true_and_result(self):
        report = score_powerup_candidates_report(
            self.state, self.inventory, self.candidates
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsNotNone(report["result"])
        self.assertTrue(report["result"]["eligible"])
        self.assertIn("candidates", report["result"])

    def test_contract_preservation_with_underlying_function(self):
        underlying = score_powerup_candidates(
            self.state, self.inventory, self.candidates
        )
        report = score_powerup_candidates_report(
            self.state, self.inventory, self.candidates
        )
        self.assertEqual(report["result"], underlying)

    def test_safety_flags_are_explicitly_false(self):
        report = score_powerup_candidates_report(
            self.state, self.inventory, self.candidates
        )
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_bad_state_is_fail_closed(self):
        report = score_powerup_candidates_report(
            None, self.inventory, self.candidates
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_bad_inventory_is_fail_closed(self):
        report = score_powerup_candidates_report(
            self.state, object(), self.candidates
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)

    def test_invalid_result_is_fail_closed_without_raising(self):
        report = score_powerup_candidates_report(
            self.state, self.inventory, {"eligible": False}
        )
        self.assertTrue(report["ok"])  # underlying returns a dict, does not raise
        self.assertFalse(report["result"]["eligible"])
        self.assertEqual(report["result"]["reason"], "INVALID_CANDIDATE_REPORT")

    def test_invalid_weights_surfaced_in_result(self):
        report = score_powerup_candidates_report(
            self.state,
            self.inventory,
            self.candidates,
            purchase_cost_weight=True,
        )
        self.assertTrue(report["ok"])
        self.assertFalse(report["result"]["eligible"])
        self.assertEqual(report["result"]["reason"], "INVALID_SCORING_WEIGHTS")

    def test_no_mutation_of_inputs(self):
        state_before = deepcopy(self.state)
        inventory_before = deepcopy(self.inventory)
        candidates_before = deepcopy(self.candidates)
        score_powerup_candidates_report(
            self.state, self.inventory, self.candidates
        )
        self.assertEqual(self.state, state_before)
        self.assertEqual(self.inventory, inventory_before)
        self.assertEqual(self.candidates, candidates_before)


if __name__ == "__main__":
    unittest.main()
