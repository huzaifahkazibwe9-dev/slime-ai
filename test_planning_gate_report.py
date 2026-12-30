import unittest
from planning_gate import evaluate_planning_report


def make_minimal_report():
    return {
        "level": 39,
        "board_dimensions": [2, 2],
        "same_board_state_confirmed": False,
        "capture_freshness": {"fresh": False},
        "board_snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "capture-1",
        "captured_at": "2026-11-23T10:00:00+00:00",
        "timestamp_identified": True,
        "conveyor_identity_verified": False,
        "gameplay_verified": False,
        "confidence_audit": {
            "game_taps_enabled": False,
            "source_snapshot_id": "sha256:" + "a" * 64,
            "snapshot_match_verified": True,
        },
        "results": [],
    }


class PlanningGateReportTests(unittest.TestCase):
    def test_valid_synthetic_report(self):
        report = make_minimal_report()
        wrapped = evaluate_planning_report(report)
        self.assertTrue(wrapped["ok"])
        self.assertIsNone(wrapped["error"])
        self.assertIsNotNone(wrapped["result"])
        self.assertIn("decision", wrapped["result"])
        self.assertFalse(wrapped["game_taps_enabled"])
        self.assertFalse(wrapped["live_execution_allowed"])
        self.assertFalse(wrapped["gameplay_verified"])

    def test_type_error_non_dict_report(self):
        wrapped = evaluate_planning_report(None)
        self.assertFalse(wrapped["ok"])
        self.assertIsNone(wrapped["result"])
        self.assertIn("must be a dict", wrapped["error"])
        self.assertFalse(wrapped["game_taps_enabled"])
        self.assertFalse(wrapped["live_execution_allowed"])
        self.assertFalse(wrapped["gameplay_verified"])

    def test_type_error_bad_candidate(self):
        report = make_minimal_report()
        wrapped = evaluate_planning_report(report, candidate_report=[])
        self.assertFalse(wrapped["ok"])
        self.assertIsNone(wrapped["result"])
        self.assertIn("must be a dict", wrapped["error"])
        self.assertFalse(wrapped["game_taps_enabled"])

    def test_type_error_bad_calibration(self):
        report = make_minimal_report()
        wrapped = evaluate_planning_report(report, conveyor_calibration="bad")
        self.assertFalse(wrapped["ok"])
        self.assertIsNone(wrapped["result"])
        self.assertIn("must be a dict", wrapped["error"])
        self.assertFalse(wrapped["gameplay_verified"])

    def test_none_optionals_allowed(self):
        report = make_minimal_report()
        wrapped = evaluate_planning_report(
            report, candidate_report=None, conveyor_calibration=None
        )
        self.assertTrue(wrapped["ok"])
        self.assertFalse(wrapped["game_taps_enabled"])

    def test_no_input_mutation(self):
        report = make_minimal_report()
        original_results = list(report["results"])
        evaluate_planning_report(report)
        self.assertEqual(report["results"], original_results)

    def test_safety_flags_on_error(self):
        wrapped = evaluate_planning_report("not-a-dict")
        self.assertFalse(wrapped["ok"])
        self.assertFalse(wrapped["game_taps_enabled"])
        self.assertFalse(wrapped["live_execution_allowed"])
        self.assertFalse(wrapped["gameplay_verified"])


if __name__ == "__main__":
    unittest.main()
