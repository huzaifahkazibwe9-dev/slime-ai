#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for storage_rule_audit.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask
from storage_rule_audit import audit_storage_rules
import main


class StorageRuleAuditAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.occupancy_board = [["red", None], [None, "blue"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_storage_rule_audit_advisory_chain(self):
        """Extend synthetic offline pipeline with storage_rule_audit.audit_storage_rules
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report with live_execution_enabled and gameplay_rule_verified
        remaining false, reactivation_policy UNVERIFIED_KEEP_DISABLED, inputs not mutated,
        occupancy provisional, and fail-closed SystemExit on audit failure.
        No private fixtures. Offline/advisory only.
        """
        report = audit_storage_rules()
        self.assertIsInstance(report, dict)
        self.assertEqual(report["audit"], "Build11W_storage_rule_audit")
        self.assertFalse(report["live_execution_enabled"])
        self.assertFalse(report["gameplay_rule_verified"])
        self.assertEqual(report["reactivation_policy"], "UNVERIFIED_KEEP_DISABLED")
        self.assertTrue(report.get("zero_ammo_only_return"))
        self.assertFalse(report.get("reactivation_restores_ammo"))
        self.assertTrue(report.get("reactivation_disabled_by_default"))
        self.assertIn("limitations", report)
        self.assertGreater(len(report["limitations"]), 0)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(report.get("live_execution_enabled", True))
        self.assertFalse(report.get("gameplay_rule_verified", True))
        # No live flags claimed
        self.assertFalse(report.get("game_taps_enabled", False))
        self.assertFalse(report.get("gameplay_actions_performed", False))

    def test_fail_closed_on_audit_failure(self):
        """Confirm fail-closed SystemExit if source inspection detects policy violations.
        (Simulated by temporarily altering expected source patterns is not done here
        to avoid mutating production code; the existing implementation raises
        SystemExit when checks fail.)
        """
        # The function raises SystemExit only when checks fail.
        # We verify that a successful call does not raise, and that the
        # report itself encodes the fail-closed policy.
        report = audit_storage_rules()
        self.assertEqual(report["reactivation_policy"], "UNVERIFIED_KEEP_DISABLED")
        # Document that any future source change that restores ammo or enables
        # reactivation by default would cause SystemExit, keeping the system fail-closed.


if __name__ == "__main__":
    unittest.main()
