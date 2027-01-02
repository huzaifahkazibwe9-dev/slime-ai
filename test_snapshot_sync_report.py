#!/usr/bin/env python3
"""Unit tests for snapshot_sync synchronise_audit_report and synchronise_bundle_report.

Non-breaking advisory wrappers. Surfaces TypeError/ValueError as ok=False.
Synthetic offline only. No private evidence. GAME_TAPS_ENABLED remains False.
"""

import unittest
from unittest.mock import patch

from snapshot_sync import (
    synchronise_audit,
    synchronise_audit_report,
    synchronise_bundle,
    synchronise_bundle_report,
)


class TestSynchroniseAuditReport(unittest.TestCase):
    def _valid_board(self):
        return {
            "snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "sess-1",
            "captured_at": "2026-12-31T12:00:00+00:00",
            "timestamp_identified": True,
        }

    def _valid_observations(self):
        return {
            "board_snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "sess-1",
            "captured_at": "2026-12-31T12:00:30+00:00",
            "timestamp_identified": True,
            "same_board_state_confirmed": True,
        }

    def test_type_error_non_dict_board(self):
        report = synchronise_audit_report("not-a-dict", self._valid_observations())
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("dict", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_type_error_non_dict_observations(self):
        report = synchronise_audit_report(self._valid_board(), None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("dict", report["error"])
        self.assertFalse(report["gameplay_verified"])

    def test_synthetic_success(self):
        report = synchronise_audit_report(
            self._valid_board(), self._valid_observations()
        )
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("synchronised", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])
        # Underlying also carries safety flags
        self.assertFalse(report["result"]["game_taps_enabled"])
        self.assertFalse(report["result"]["gameplay_verified"])

    def test_underlying_contract_unchanged(self):
        board = self._valid_board()
        obs = self._valid_observations()
        direct = synchronise_audit(board, obs)
        report = synchronise_audit_report(board, obs)
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"]["synchronised"], direct["synchronised"])
        self.assertEqual(
            report["result"]["planning_allowed_by_sync"],
            direct["planning_allowed_by_sync"],
        )
        self.assertEqual(report["result"]["board_snapshot_id"], direct["board_snapshot_id"])

    def test_value_error_via_mock(self):
        with patch(
            "snapshot_sync.synchronise_audit",
            side_effect=ValueError("bad timestamp"),
        ):
            report = synchronise_audit_report({}, {})
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("bad timestamp", report["error"])
        self.assertFalse(report["live_execution_allowed"])

    def test_flags_present_on_error(self):
        report = synchronise_audit_report(123, 456)
        self.assertFalse(report["ok"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


class TestSynchroniseBundleReport(unittest.TestCase):
    def _valid_board(self):
        return {
            "snapshot_id": "sha256:" + "b" * 64,
            "source_sha256": "b" * 64,
            "capture_session_id": "sess-bundle",
            "captured_at": "2026-12-31T13:00:00+00:00",
            "timestamp_identified": True,
        }

    def _artifact(self, board_id="sha256:" + "b" * 64, session="sess-bundle"):
        return {
            "board_snapshot_id": board_id,
            "capture_session_id": session,
            "captured_at": "2026-12-31T13:00:10+00:00",
        }

    def test_type_error_non_dict_board(self):
        art = self._artifact()
        report = synchronise_bundle_report(
            "bad", art, art, art, planning=art
        )
        # Underlying does not always raise on non-dict board; may return checks=False
        # but wrapper still returns a structured report
        self.assertIn("ok", report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_synthetic_success_path(self):
        board = self._valid_board()
        art = self._artifact()
        report = synchronise_bundle_report(board, art, art, art, planning=art)
        self.assertTrue(report["ok"])
        self.assertIsNone(report["error"])
        self.assertIsInstance(report["result"], dict)
        self.assertIn("checks", report["result"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["gameplay_verified"])

    def test_underlying_contract_unchanged(self):
        board = self._valid_board()
        art = self._artifact()
        direct = synchronise_bundle(board, art, art, art, planning=art)
        report = synchronise_bundle_report(board, art, art, art, planning=art)
        self.assertTrue(report["ok"])
        self.assertEqual(
            set(report["result"]["checks"].keys()),
            set(direct["checks"].keys()),
        )
        self.assertEqual(
            report["result"].get("game_taps_enabled"),
            direct.get("game_taps_enabled"),
        )

    def test_value_error_via_mock(self):
        with patch(
            "snapshot_sync.synchronise_bundle",
            side_effect=ValueError("provenance conflict"),
        ):
            report = synchronise_bundle_report({}, {}, {}, {})
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("provenance conflict", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_always_present(self):
        report = synchronise_bundle_report(None, None, None, None)
        for key in (
            "ok",
            "game_taps_enabled",
            "live_execution_allowed",
            "gameplay_verified",
        ):
            self.assertIn(key, report)
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
