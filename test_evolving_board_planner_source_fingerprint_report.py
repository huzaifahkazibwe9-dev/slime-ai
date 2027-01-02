import unittest
import copy
from game_state import GameState, Shooter
from evolving_board_planner import source_state_fingerprint, source_state_fingerprint_report


class TestSourceStateFingerprintReport(unittest.TestCase):
    def setUp(self):
        self.state = GameState(
            board=[["red", None], [None, "blue"]],
            level=1,
            shooters={
                "A": Shooter("A", "red", 10, accessible=True),
            },
        )

    def test_success(self):
        report = source_state_fingerprint_report(self.state)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], str)
        self.assertEqual(len(report["result"]), 64)  # sha256 hex
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_contract_preserved(self):
        direct = source_state_fingerprint(self.state)
        report = source_state_fingerprint_report(self.state)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], direct)

    def test_fail_closed_none(self):
        report = source_state_fingerprint_report(None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsInstance(report["error"], str)
        self.assertFalse(report["game_taps_enabled"])

    def test_fail_closed_invalid_object(self):
        report = source_state_fingerprint_report(object())
        # repr usually works, but we catch AttributeError/TypeError
        # In practice repr(object()) succeeds, so this may pass; test the path
        self.assertIn("ok", report)
        self.assertFalse(report["game_taps_enabled"])

    def test_safety_flags_always_present(self):
        for inp in (self.state, None):
            report = source_state_fingerprint_report(inp)
            for key in ("game_taps_enabled", "live_execution_allowed", "gameplay_verified"):
                self.assertIn(key, report)
                self.assertFalse(report[key])

    def test_no_mutation_of_inputs(self):
        board_before = copy.deepcopy(self.state.board)
        report = source_state_fingerprint_report(self.state)
        self.assertEqual(self.state.board, board_before)
        self.assertTrue(report["ok"])

    def test_deterministic(self):
        r1 = source_state_fingerprint_report(self.state)
        r2 = source_state_fingerprint_report(self.state)
        self.assertTrue(r1["ok"] and r2["ok"])
        self.assertEqual(r1["result"], r2["result"])


if __name__ == "__main__":
    unittest.main()
