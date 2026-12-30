import unittest
from readiness_coordinator import assess_report
from game_state import GameState


def make_state():
    board = [["empty"] * 35 for _ in range(35)]
    state = GameState(board=board)
    state.colour_mappings_verified = False
    return state


class TestAssessReport(unittest.TestCase):
    def test_valid_synthetic_returns_ok_with_flags(self):
        state = make_state()
        report = assess_report(state, {}, {}, {}, {})
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsNotNone(report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertFalse(report["result"]["autonomous_play_ready"])

    def test_typeerror_non_gamestate(self):
        report = assess_report("not a state", {}, {}, {}, {})
        self.assertFalse(report["ok"])
        self.assertIn("GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_non_dict_audit(self):
        state = make_state()
        report = assess_report(state, "not dict", {}, {}, {})
        self.assertFalse(report["ok"])
        self.assertIn("dict", report["error"])

    def test_typeerror_non_dict_calibration(self):
        state = make_state()
        report = assess_report(state, {}, None, {}, {})
        self.assertFalse(report["ok"])
        self.assertIn("dict", report["error"])

    def test_typeerror_non_dict_identity(self):
        state = make_state()
        report = assess_report(state, {}, {}, 123, {})
        self.assertFalse(report["ok"])
        self.assertIn("dict", report["error"])

    def test_typeerror_non_dict_firing(self):
        state = make_state()
        report = assess_report(state, {}, {}, {}, [])
        self.assertFalse(report["ok"])
        self.assertIn("dict", report["error"])

    def test_flags_present_on_error(self):
        report = assess_report(None, None, None, None, None)
        self.assertFalse(report["ok"])
        for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
            self.assertIn(key, report)
            self.assertFalse(report[key])

    def test_no_input_mutation(self):
        state = make_state()
        audit = {"a": 1}
        cal = {"b": 2}
        ident = {"c": 3}
        fire = {"d": 4}
        orig_audit = dict(audit)
        orig_board_len = len(state.board)
        report = assess_report(state, audit, cal, ident, fire)
        self.assertTrue(report["ok"])
        self.assertEqual(audit, orig_audit)
        self.assertEqual(len(state.board), orig_board_len)
        self.assertFalse(state.colour_mappings_verified)


if __name__ == "__main__":
    unittest.main()
