import unittest
from accessibility_utils import normalize_accessible_ids, normalize_accessible_ids_report


class NormalizeAccessibleIdsReportTests(unittest.TestCase):
    def test_valid_list_success(self):
        report = normalize_accessible_ids_report(["a", "b", 3])
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], {"a", "b", "3"})
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_none_success_empty(self):
        report = normalize_accessible_ids_report(None)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], set())
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_empty_iterable_success(self):
        report = normalize_accessible_ids_report([])
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], set())
        self.assertIsNone(report["error"])

    def test_string_type_error(self):
        report = normalize_accessible_ids_report("abc")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("string or mapping", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_dict_type_error(self):
        report = normalize_accessible_ids_report({"a": 1})
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsNotNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_non_iterable_type_error(self):
        report = normalize_accessible_ids_report(42)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsNotNone(report["error"])

    def test_bool_item_type_error(self):
        report = normalize_accessible_ids_report([True])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-bool", report["error"])

    def test_empty_string_value_error(self):
        report = normalize_accessible_ids_report([""])
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("non-empty", report["error"])

    def test_no_input_mutation(self):
        original = ["x", "y"]
        snapshot = list(original)
        report = normalize_accessible_ids_report(original)
        self.assertTrue(report["ok"])
        self.assertEqual(original, snapshot)

    def test_underlying_contract_unchanged(self):
        # Existing function still returns set, not report
        self.assertEqual(normalize_accessible_ids(["z"]), {"z"})


if __name__ == "__main__":
    unittest.main()
