#!/usr/bin/env python3
"""Unit tests for storage_rule_audit.audit_storage_rules_report.

Non-breaking advisory wrapper. Surfaces TypeError/ValueError/AttributeError/SystemExit
as ok=False. Synthetic offline only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import unittest
from unittest.mock import patch

from storage_rule_audit import audit_storage_rules, audit_storage_rules_report


class TestAuditStorageRulesReport(unittest.TestCase):
    def test_valid_synthetic_success(self):
        report = audit_storage_rules_report()
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["audit"], "Build11W_storage_rule_audit")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying also carries the flags
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])
        self.assertEqual(report["result"]["reactivation_policy"], "UNVERIFIED_KEEP_DISABLED")

    def test_underlying_contract_unchanged(self):
        direct = audit_storage_rules()
        report = audit_storage_rules_report()
        self.assertTrue(report["ok"])
        # Compare key fields; timestamps or file writes may differ slightly but core should match
        self.assertEqual(report["result"]["audit"], direct["audit"])
        self.assertEqual(report["result"]["reactivation_policy"], direct["reactivation_policy"])
        self.assertEqual(report["result"]["zero_ammo_only_return"], direct["zero_ammo_only_return"])
        self.assertFalse(report["result"]["gameplay_verified"])

    def test_flags_present_on_success(self):
        report = audit_storage_rules_report()
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_system_exit_surfaces_as_error(self):
        with patch("storage_rule_audit.audit_storage_rules", side_effect=SystemExit("AUDIT FAILED")):
            report = audit_storage_rules_report()
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("AUDIT FAILED", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_surfaces_as_error(self):
        with patch("storage_rule_audit.audit_storage_rules", side_effect=TypeError("bad type")):
            report = audit_storage_rules_report()
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("bad type", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_attribute_error_surfaces_as_error(self):
        with patch("storage_rule_audit.audit_storage_rules", side_effect=AttributeError("missing attr")):
            report = audit_storage_rules_report()
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("missing attr", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_value_error_surfaces_as_error(self):
        with patch("storage_rule_audit.audit_storage_rules", side_effect=ValueError("bad value")):
            report = audit_storage_rules_report()
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("bad value", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_error(self):
        with patch("storage_rule_audit.audit_storage_rules", side_effect=SystemExit("fail")):
            report = audit_storage_rules_report()
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
