#!/usr/bin/env python3
"""Unit tests for controller.controller_status_report.

Non-breaking advisory wrapper. Surfaces TypeError/ValueError as ok=False.
Synthetic offline only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import json
import tempfile
import unittest
from pathlib import Path

from controller import SlimeController, controller_status_report


class TestControllerStatusReport(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.data_dir = Path(self.tmpdir.name)

    def test_valid_synthetic_success_no_report(self):
        controller = SlimeController(data_dir=self.data_dir)
        report = controller_status_report(controller)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertEqual(report["result"]["mode"], "PLAN_ONLY")
        self.assertFalse(report["result"]["plan_available"])
        self.assertEqual(report["result"]["decision"], "NO_REPORT")
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])

    def test_valid_synthetic_with_report(self):
        report_path = self.data_dir / "orchestration_latest.json"
        report_path.write_text(json.dumps({
            "decision": "VERIFIED_PLAN_AVAILABLE_BUT_LIVE_ACTIONS_DISABLED",
            "evidence": {"evidence_gate_passed": True},
            "planner": {"recommended_group": "g1"},
        }))
        controller = SlimeController(data_dir=self.data_dir)
        report = controller_status_report(controller)
        self.assertTrue(report["ok"])
        self.assertTrue(report["result"]["plan_available"])
        self.assertTrue(report["result"]["evidence_gate_passed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_paused_status(self):
        controller = SlimeController(data_dir=self.data_dir)
        controller.paused = True
        report = controller_status_report(controller)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["mode"], "PAUSED")
        self.assertTrue(report["result"]["paused"])
        self.assertFalse(report["result"]["game_taps_enabled"])

    def test_bad_controller_type_error(self):
        report = controller_status_report(None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("controller must be a SlimeController instance", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_bad_controller_int_type_error(self):
        report = controller_status_report(42)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("controller must be a SlimeController instance", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_contract_preserved(self):
        controller = SlimeController(data_dir=self.data_dir)
        direct = controller.status()
        report = controller_status_report(controller)
        self.assertEqual(report["result"], direct)
        self.assertTrue(report["ok"])
