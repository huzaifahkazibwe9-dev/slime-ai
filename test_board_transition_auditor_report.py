import unittest

from board_transition_auditor import audit_transition, audit_transition_report


class TestBoardTransitionAuditorReport(unittest.TestCase):
    def test_valid_removal_report(self):
        report = audit_transition_report(
            [["cyan", "white"]], [[None, "white"]]
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertTrue(report["result"]["valid"])
        self.assertEqual(report["result"]["removed"], 1)
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_invalid_addition_report(self):
        report = audit_transition_report(
            [[None, "white"]], [["cyan", "white"]]
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["result"]["valid"])
        self.assertEqual(report["result"]["added"], 1)
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_recolour_report(self):
        report = audit_transition_report([["cyan"]], [["blue"]])
        self.assertFalse(report["ok"])
        self.assertEqual(report["result"]["recoloured"], 1)
        self.assertIs(report["game_taps_enabled"], False)

    def test_type_error_surfaced_as_report(self):
        report = audit_transition_report(None, [["cyan"]])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("lists", report["error"].lower())
        self.assertIs(report["game_taps_enabled"], False)
        self.assertIs(report["live_execution_allowed"], False)
        self.assertIs(report["gameplay_verified"], False)

    def test_value_error_surfaced_as_report(self):
        report = audit_transition_report(
            [["cyan"]], [["cyan"], ["white"]]
        )
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("row", report["error"].lower())
        self.assertIs(report["game_taps_enabled"], False)

    def test_empty_board_value_error_report(self):
        report = audit_transition_report([], [])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIs(report["game_taps_enabled"], False)

    def test_flags_always_present(self):
        cases = (
            ([["cyan", "white"]], [[None, "white"]]),
            ([[None]], [["cyan"]]),
            (None, [["cyan"]]),
            ([[""]], [[None]]),
        )
        for before, after in cases:
            report = audit_transition_report(before, after)
            for key in (
                "game_taps_enabled",
                "live_execution_allowed",
                "gameplay_verified",
            ):
                self.assertIn(key, report)
                self.assertIs(report[key], False)

    def test_underlying_contract_unchanged(self):
        # Existing dict contract must remain intact.
        result = audit_transition(
            [["cyan", "white"]], [[None, "white"]]
        )
        self.assertTrue(result["valid"])
        self.assertIn("removed", result)
        self.assertIs(result["game_taps_enabled"], False)
        self.assertIs(result["gameplay_verified"], False)

    def test_no_mutation_of_inputs(self):
        before = [["cyan"]]
        after = [[None]]
        audit_transition_report(before, after)
        self.assertEqual(before, [["cyan"]])
        self.assertEqual(after, [[None]])


if __name__ == "__main__":
    unittest.main()
