import unittest
from colour_mapping_auditor import audit_report


class TestColourMappingAuditorReport(unittest.TestCase):
    def setUp(self):
        self.valid_board = {
            "board": [["red", "blue"], ["red", None]],
            "raw_rgb": [[[255, 0, 0], [0, 0, 255]], [[255, 0, 0], [0, 0, 0]]],
            "grid_size": [2, 2],
        }
        self.valid_shooters = {
            "visible_shooters": [
                {
                    "id": "s1",
                    "color": {"name": "red", "rgb": [255, 0, 0]},
                }
            ]
        }
        self.valid_mapping = {
            "mappings": {
                "red": {"median_rgb": [255, 0, 0]}
            }
        }

    def test_valid_audit_report(self):
        report = audit_report(self.valid_board, self.valid_shooters, self.valid_mapping)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("results", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_non_dict_board(self):
        report = audit_report("not a dict", self.valid_shooters, self.valid_mapping)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("dict", report["error"].lower())
        self.assertFalse(report["game_taps_enabled"])

    def test_value_error_missing_board_key(self):
        bad = {"raw_rgb": []}
        report = audit_report(bad, self.valid_shooters, self.valid_mapping)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("board", report["error"].lower())

    def test_type_error_bad_shooters(self):
        report = audit_report(self.valid_board, "not a dict", self.valid_mapping)
        self.assertFalse(report["ok"])
        self.assertIn("dict", report["error"].lower())

    def test_safety_flags_always_present(self):
        report = audit_report(self.valid_board, self.valid_shooters, self.valid_mapping)
        for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
            self.assertIn(key, report)
            self.assertFalse(report[key])

    def test_no_mutation_of_inputs(self):
        board_before = [row[:] for row in self.valid_board["board"]]
        report = audit_report(self.valid_board, self.valid_shooters, self.valid_mapping)
        self.assertEqual(self.valid_board["board"], board_before)
        self.assertTrue(report["ok"])


if __name__ == "__main__":
    unittest.main()
