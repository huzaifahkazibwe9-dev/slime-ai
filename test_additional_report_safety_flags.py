"""Additional synthetic offline regression ensuring more report wrappers
always expose explicit fail-closed safety flags.

Never enables gameplay taps. Offline/advisory only.
"""
import unittest

from colour_mapping_auditor import distance_report
from evidence_coordinator import is_edge_report
from game_state import GameState, Shooter
from planner import evaluate_group_report


class TestAdditionalReportSafetyFlags(unittest.TestCase):
    def _assert_common_safety(self, report):
        self.assertIsInstance(report, dict)
        self.assertIn("ok", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_game_state_dimension_reports(self):
        state = GameState(board=[["red", None], [None, "cyan"]])
        for report in (state.height_report(), state.width_report()):
            self._assert_common_safety(report)
            self.assertTrue(report["ok"])
            self.assertEqual(report["result"], 2)
            self.assertIsNone(report["error"])

        # Failure path: empty board still succeeds (height/width 0) but we
        # exercise a malformed case via a non-GameState if possible.
        # Direct property access on invalid object is not the wrapper path.
        # Wrapper on valid empty board:
        empty = GameState(board=[])
        empty_h = empty.height_report()
        self._assert_common_safety(empty_h)
        self.assertTrue(empty_h["ok"])
        self.assertEqual(empty_h["result"], 0)

    def test_evaluate_group_report_success_and_failure(self):
        shooter = Shooter(id="s1", color="red", ammo=3)
        state = GameState(board=[["red"]], shooters={"s1": shooter})
        success = evaluate_group_report(state, ["s1"])
        self._assert_common_safety(success)
        self.assertTrue(success["ok"])
        self.assertIsInstance(success["result"], int)
        self.assertIsNone(success["error"])

        failure = evaluate_group_report("not-a-state", ["s1"])
        self._assert_common_safety(failure)
        self.assertFalse(failure["ok"])
        self.assertIsNone(failure["result"])
        self.assertIsNotNone(failure["error"])

    def test_distance_report_success_and_failure(self):
        success = distance_report((0, 0, 0), (1, 1, 1))
        self._assert_common_safety(success)
        self.assertTrue(success["ok"])
        self.assertIsInstance(success["result"], float)
        self.assertIsNone(success["error"])

        failure = distance_report("bad", (1, 1, 1))
        self._assert_common_safety(failure)
        self.assertFalse(failure["ok"])
        self.assertIsNone(failure["result"])
        self.assertIsNotNone(failure["error"])

    def test_is_edge_report_success_and_failure(self):
        success = is_edge_report(0, 0, 5, 5)
        self._assert_common_safety(success)
        self.assertTrue(success["ok"])
        self.assertIsInstance(success["result"], bool)
        self.assertIsNone(success["error"])

        failure = is_edge_report("bad", 0, 5, 5)
        self._assert_common_safety(failure)
        self.assertFalse(failure["ok"])
        self.assertIsNone(failure["result"])
        self.assertIsNotNone(failure["error"])


if __name__ == "__main__":
    unittest.main()
