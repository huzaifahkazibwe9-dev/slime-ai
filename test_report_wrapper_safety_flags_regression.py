"""Synthetic offline regression ensuring report wrappers always expose
explicit fail-closed safety flags.

Never enables gameplay taps. Offline/advisory only.
"""
import unittest

from ammo_reconciliation import reconcile_simulated_ammo_report
from annotation_validator import validate_annotation_report
from geometry_validation import validate_calibration_report
from occupancy_mask import build_occupancy_mask_report
from shooter_order_planner import prepare_groups_report, score_result_report


class TestReportWrapperSafetyFlags(unittest.TestCase):
    def _assert_common_safety(self, report):
        self.assertIn("ok", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_prepare_groups_report_success_and_failure(self):
        shooters = [{"id": "s1", "colour": "red", "ammo": 1, "direction": "top_down", "lane": 0}]
        success = prepare_groups_report(shooters)
        self._assert_common_safety(success)
        self.assertTrue(success["ok"])
        self.assertIn("result", success)
        self.assertIsNone(success["error"])

        failure = prepare_groups_report("not-a-list")
        self._assert_common_safety(failure)
        self.assertFalse(failure["ok"])
        self.assertIsNone(failure["result"])
        self.assertIsNotNone(failure["error"])

    def test_score_result_report_success_and_failure(self):
        valid = {
            "results": [{"status": "OK"}],
            "total_pixels_removed": 1,
            "remaining_pixels": 0,
            "total_shots_used": 1,
        }
        success = score_result_report(valid)
        self._assert_common_safety(success)
        self.assertTrue(success["ok"])
        self.assertIn("result", success)

        failure = score_result_report({})
        self._assert_common_safety(failure)
        self.assertFalse(failure["ok"])

    def test_occupancy_mask_report_success_and_failure(self):
        board = [["red", None], [None, "cyan"]]
        success = build_occupancy_mask_report(board)
        self._assert_common_safety(success)
        self.assertTrue(success["ok"])

        failure = build_occupancy_mask_report("not-a-board")
        self._assert_common_safety(failure)
        self.assertFalse(failure["ok"])

    def test_ammo_reconcile_report_safety(self):
        success = reconcile_simulated_ammo_report(5, 2, 3)
        self._assert_common_safety(success)
        self.assertTrue(success["ok"])

        # Invalid counts still return a structured result; wrapper succeeds
        # but the inner result is fail-closed.
        invalid = reconcile_simulated_ammo_report(-1, 0, 0)
        self._assert_common_safety(invalid)
        self.assertTrue(invalid["ok"])
        self.assertFalse(invalid["result"]["consistent"])

    def test_annotation_and_geometry_failure_safety(self):
        # Annotation report uses an errors list (does not raise on bad path-like input).
        ann_fail = validate_annotation_report("not-a-dict")
        self._assert_common_safety(ann_fail)
        self.assertFalse(ann_fail["ok"])
        self.assertIn("errors", ann_fail)
        self.assertTrue(len(ann_fail["errors"]) > 0)

        # Geometry report raises and surfaces as ok=False with error key.
        geo_fail = validate_calibration_report("not-a-dict")
        self._assert_common_safety(geo_fail)
        self.assertFalse(geo_fail["ok"])
        self.assertIsNone(geo_fail["result"])
        self.assertIsNotNone(geo_fail["error"])


if __name__ == "__main__":
    unittest.main()
