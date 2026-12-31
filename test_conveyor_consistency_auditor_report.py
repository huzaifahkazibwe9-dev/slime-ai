import unittest
from conveyor_consistency_auditor import build_consistency_report_report, EXPECTED_ORDER


class BuildConsistencyReportReportTests(unittest.TestCase):
    def _minimal_valid_inputs(self):
        timeline = {
            "sequence": EXPECTED_ORDER,
            "snapshots": [
                {"side": side, "white_candidate": {"position_id": "bottom_1", "ammunition": 5},
                 "blue_cyan_candidate": {"position_id": "bottom_2", "ammunition": 4}}
                for side in EXPECTED_ORDER
            ],
        }
        # Adjust position_ids to match expected keys roughly for non-error path if possible,
        # but for success we mainly care that it returns ok=True without raising.
        original = {
            "bottom_1": {"position_id": "bottom_1", "ammunition": 5},
            "bottom_2": {"position_id": "bottom_2", "ammunition": 4},
        }
        return timeline, original

    def test_valid_synthetic_success(self):
        timeline, original = self._minimal_valid_inputs()
        report = build_consistency_report_report(timeline, original)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["report_type"], "conveyor_consistency_audit")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_non_dict_timeline(self):
        report = build_consistency_report_report(None, {})
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("timeline must be a dict", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_non_dict_original(self):
        report = build_consistency_report_report({}, None)
        self.assertFalse(report["ok"])
        self.assertIn("original must be a dict", report["error"])

    def test_typeerror_on_invalid_original_item(self):
        report = build_consistency_report_report({}, {"pos": "not-a-dict"})
        self.assertFalse(report["ok"])
        self.assertIn("must be a dict", report["error"])

    def test_typeerror_on_non_list_snapshots(self):
        timeline = {"sequence": EXPECTED_ORDER, "snapshots": "not-a-list"}
        report = build_consistency_report_report(timeline, {})
        self.assertFalse(report["ok"])
        self.assertIn("snapshots must be a list", report["error"])

    def test_flag_presence_on_error(self):
        report = build_consistency_report_report("bad", "worse")
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_no_input_mutation(self):
        timeline = {"sequence": EXPECTED_ORDER, "snapshots": []}
        original = {"bottom_1": {"ammunition": 3}}
        before_t = dict(timeline)
        before_o = dict(original)
        build_consistency_report_report(timeline, original)
        self.assertEqual(timeline, before_t)
        self.assertEqual(original, before_o)


if __name__ == "__main__":
    unittest.main()
