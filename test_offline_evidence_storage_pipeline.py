"""Additional offline synthetic pipeline chains for evidence and storage consistency.

Pure in-memory / source-inspection only. No private fixtures. Never enables
gameplay taps. Complements test_offline_synthetic_pipeline.py.
"""

import unittest
from copy import deepcopy


class OfflineEvidenceStoragePipelineTests(unittest.TestCase):
    def test_evidence_coordinator_and_occupancy_mask_chain_keeps_flags_false(self):
        """Chain evidence_coordinator.audit_transition with occupancy_mask on pure
        in-memory boards. Confirms interior-change status, transition_verified /
        tile_removals_verified / game_taps_enabled remain false, occupancy stays
        provisional, and inputs are not mutated. Fail-closed on invalid boards.
        In-memory only; no private fixtures.
        """
        from evidence_coordinator import audit_transition
        from occupancy_mask import build_occupancy_mask

        # EDGE_WIDTH=2 requires at least 5x5 boards
        previous = [
            ["red", "red", "blue", "green", "red"],
            ["blue", None, "blue", None, "green"],
            ["green", "red", "blue", "red", None],
            [None, "green", None, "blue", "red"],
            ["red", None, "green", "blue", "green"],
        ]
        current = deepcopy(previous)
        current[2][2] = None  # interior cell cleared
        original_previous = deepcopy(previous)
        original_current = deepcopy(current)

        report = audit_transition(previous, current)
        self.assertEqual(report["status"], "INTERIOR_CHANGE_REQUIRES_REVIEW")
        self.assertEqual(report["changed_cells"], 1)
        self.assertEqual(report["interior_changes"], 1)
        self.assertEqual(report["edge_changes"], 0)
        self.assertFalse(report["transition_verified"])
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report.get("live_execution_allowed", False))

        self.assertEqual(previous, original_previous)
        self.assertEqual(current, original_current)

        mask = build_occupancy_mask(current)
        self.assertIsInstance(mask, dict)
        self.assertFalse(mask.get("occupancy_verified", False))
        self.assertFalse(mask.get("game_taps_enabled", False))
        self.assertFalse(mask.get("gameplay_verified", False))
        self.assertEqual(current, original_current)

        with self.assertRaises(TypeError):
            audit_transition("not-a-list", current)
        with self.assertRaises(TypeError):
            audit_transition(previous, None)
        with self.assertRaises(TypeError):
            audit_transition([["red"]], [123])
        with self.assertRaises(ValueError):
            audit_transition([], current)
        with self.assertRaises(ValueError):
            audit_transition([["red"]], [["red", "blue"]])
        with self.assertRaises(ValueError):
            audit_transition(
                [["red", "blue"], ["green", None]],
                [["red", None], ["green", None]],
            )

    def test_storage_rule_audit_and_conveyor_consistency_keep_safety_flags_false(self):
        """Chain storage_rule_audit and conveyor_consistency_auditor on pure
        in-memory / source-inspection paths. Confirms reactivation stays
        UNVERIFIED_KEEP_DISABLED, live_execution_enabled / gameplay flags remain
        false, and build_consistency_report is fail-closed on invalid inputs.
        No private fixtures.
        """
        from storage_rule_audit import audit_storage_rules
        from conveyor_consistency_auditor import build_consistency_report

        storage = audit_storage_rules()
        self.assertIsInstance(storage, dict)
        self.assertEqual(storage["audit"], "Build11W_storage_rule_audit")
        self.assertTrue(storage["zero_ammo_only_return"])
        self.assertFalse(storage["reactivation_restores_ammo"])
        self.assertTrue(storage["reactivation_disabled_by_default"])
        self.assertFalse(storage["live_execution_enabled"])
        self.assertFalse(storage["gameplay_rule_verified"])
        self.assertEqual(storage["reactivation_policy"], "UNVERIFIED_KEEP_DISABLED")

        timeline = {
            "sequence": ["bottom", "right", "top", "left"],
            "snapshots": [{}, {}, {}, {}],
        }
        original = {
            "bottom_1": {"colour": "white", "ammo": 2},
            "right_2": {"colour": "white", "ammo": 1},
        }
        report = build_consistency_report(timeline, original)
        self.assertIsInstance(report, dict)
        self.assertEqual(report["report_type"], "conveyor_consistency_audit")
        self.assertFalse(report["sequence_confirmed_by_user"])
        self.assertFalse(report["timestamps_known"])
        self.assertFalse(report["identity_verified"])
        self.assertFalse(report["gameplay_taps_enabled"])
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("gameplay_verified", False))
        self.assertIn("limitations", report)
        self.assertTrue(any("No live gameplay" in lim for lim in report["limitations"]))

        with self.assertRaises(TypeError):
            build_consistency_report("not-a-dict", original)
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, "not-a-dict")
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, {123: {"colour": "white"}})
        with self.assertRaises(TypeError):
            build_consistency_report(timeline, {"pos": "not-a-dict"})
        with self.assertRaises(TypeError):
            build_consistency_report(
                {"sequence": ["bottom", "right", "top", "left"], "snapshots": "bad"},
                original,
            )


if __name__ == "__main__":
    unittest.main()
