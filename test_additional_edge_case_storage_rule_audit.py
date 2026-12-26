#!/usr/bin/env python3
"""Additional edge-case regressions for storage_rule_audit.audit_storage_rules.

Confirm the pure source-inspection path always returns advisory flags
(live_execution_enabled=False, gameplay_rule_verified=False) and a
UNVERIFIED_KEEP_DISABLED policy when the implementation matches the
expected zero-ammo-only / no-restore pattern. Cover the fail-closed
report-write OSError path without aborting the audit checks.
Offline/advisory only. No private fixtures. GAME_TAPS_ENABLED remains False.
"""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from storage_rule_audit import audit_storage_rules


class AdditionalEdgeCaseStorageRuleAuditTests(unittest.TestCase):
    def test_audit_returns_advisory_report(self):
        report = audit_storage_rules()
        self.assertIsInstance(report, dict)
        self.assertFalse(report["live_execution_enabled"])
        self.assertFalse(report["gameplay_rule_verified"])
        self.assertEqual(report["reactivation_policy"], "UNVERIFIED_KEEP_DISABLED")
        self.assertTrue(report["zero_ammo_only_return"])
        self.assertFalse(report["reactivation_restores_ammo"])
        self.assertTrue(report["reactivation_disabled_by_default"])
        self.assertIn("limitations", report)
        self.assertIsInstance(report["limitations"], list)
        self.assertTrue(report.get("report_written"))

    def test_report_write_oserror_is_fail_closed(self):
        with patch.object(Path, "write_text", side_effect=OSError("disk full")):
            report = audit_storage_rules()
        self.assertFalse(report["report_written"])
        self.assertIn("report_write_error", report)
        self.assertFalse(report["live_execution_enabled"])
        self.assertFalse(report["gameplay_rule_verified"])
        self.assertEqual(report["reactivation_policy"], "UNVERIFIED_KEEP_DISABLED")

    def test_report_file_contains_expected_keys_when_written(self):
        # Clean any prior artifact then re-run
        report_path = Path("data/storage_rule_audit_latest.json")
        if report_path.exists():
            report_path.unlink()
        report = audit_storage_rules()
        self.assertTrue(report_path.is_file())
        written = json.loads(report_path.read_text())
        self.assertFalse(written["live_execution_enabled"])
        self.assertFalse(written["gameplay_rule_verified"])
        self.assertEqual(written["audit"], "Build11W_storage_rule_audit")


if __name__ == "__main__":
    unittest.main()
