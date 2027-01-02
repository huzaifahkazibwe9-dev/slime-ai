#!/usr/bin/env python3
"""Additional edge-case regressions for planning_gate.evaluate_planning.

Covers non-dict inputs (TypeError), bool observed_ammo treated as unavailable,
malformed results structure (input_validation_errors, no eligibility), and
confirms a minimal pure synthetic report produces advisory output with
game_taps_enabled=False / gameplay_verified=False and inputs not mutated.
Offline/advisory only. No private fixtures.
"""

import copy
import unittest

import main
from planning_gate import evaluate_planning


MINIMAL_REPORT = {
    "level": 1,
    "board_snapshot_id": "sha256:" + "b" * 64,
    "capture_session_id": "session-test",
    "captured_at": "2026-12-21T08:00:00+00:00",
    "timestamp_identified": True,
    "results": [
        {
            "position_id": "p1",
            "observed_ammo": 5,
            "scenarios": [
                {"target_colour": "red", "exposed_matching_count": 1, "status": "reachable"},
            ],
        },
    ],
}


class AdditionalPlanningGateEdgeCases(unittest.TestCase):
    def test_non_dict_report_raises_type_error(self):
        for bad in (None, 42, [], "str"):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    evaluate_planning(bad)

    def test_non_dict_candidate_report_raises_type_error(self):
        with self.assertRaises(TypeError):
            evaluate_planning(MINIMAL_REPORT, candidate_report=42)

    def test_bool_observed_ammo_treated_as_unavailable(self):
        report = copy.deepcopy(MINIMAL_REPORT)
        report["results"][0]["observed_ammo"] = True
        result = evaluate_planning(report)
        self.assertEqual(result["counts"]["zero_ammunition"], 1)
        self.assertEqual(result["counts"]["eligible_scenarios"], 0)
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])

    def test_malformed_results_not_list_produces_validation_errors(self):
        report = copy.deepcopy(MINIMAL_REPORT)
        report["results"] = "not-a-list"
        result = evaluate_planning(report)
        self.assertIn("results must be a list", result["input_validation_errors"])
        self.assertEqual(result["counts"]["scenarios_checked"], 0)
        self.assertEqual(result["decision"], "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertFalse(result["game_taps_enabled"])

    def test_non_dict_position_in_results_skipped_with_error(self):
        report = copy.deepcopy(MINIMAL_REPORT)
        report["results"] = [42, MINIMAL_REPORT["results"][0]]
        result = evaluate_planning(report)
        self.assertTrue(any("results[0] must be an object" in e for e in result["input_validation_errors"]))
        # Still processes the valid one but structure invalid blocks eligibility
        self.assertEqual(result["counts"]["scenarios_checked"], 1)
        self.assertEqual(result["counts"]["eligible_scenarios"], 0)

    def test_minimal_synthetic_advisory_only_no_mutation_no_taps(self):
        report = copy.deepcopy(MINIMAL_REPORT)
        original = copy.deepcopy(report)
        result = evaluate_planning(report)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["decision"], "NO_VERIFIED_PLANNING_CANDIDATES")
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["actions_performed"])
        # Inputs not mutated
        self.assertEqual(report, original)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
