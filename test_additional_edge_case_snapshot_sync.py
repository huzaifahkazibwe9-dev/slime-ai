import unittest
from datetime import datetime, timezone, timedelta
from snapshot_sync import (
    synchronise_audit,
    synchronise_bundle,
    validate_capture_freshness,
    _parse_aware_timestamp,
)


class AdditionalSnapshotSyncEdgeCases(unittest.TestCase):
    def test_synchronise_audit_rejects_non_dict(self):
        valid = {"snapshot_id": "sha256:" + "a" * 64, "capture_session_id": "s1"}
        for bad in (None, [], "board", 42, True, 3.14):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    synchronise_audit(bad, valid)
                with self.assertRaises(TypeError):
                    synchronise_audit(valid, bad)

    def test_parse_aware_timestamp_rejects_non_string_non_none(self):
        for bad in (123, 12.3, True, False, [], {}, b"bytes"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    _parse_aware_timestamp(bad)

    def test_parse_aware_timestamp_returns_none_for_invalid_strings(self):
        for bad in ("", "   ", "not-a-date", "2026-11-23", "2026-11-23T10:00:00"):
            with self.subTest(bad=bad):
                self.assertIsNone(_parse_aware_timestamp(bad))

    def test_validate_capture_freshness_rejects_bad_now(self):
        ts = "2026-11-23T10:00:00+00:00"
        for bad in ("now", datetime(2026, 11, 23, 10, 0), 123, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_capture_freshness(ts, ts, now=bad)

    def test_validate_capture_freshness_rejects_bad_thresholds(self):
        ts = "2026-11-23T10:00:00+00:00"
        now = datetime(2026, 11, 23, 10, 0, tzinfo=timezone.utc)
        for bad in (None, "300", True, False, -1, float("nan"), float("inf"), []):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_capture_freshness(ts, ts, now=now, max_age_seconds=bad)
                with self.assertRaises(ValueError):
                    validate_capture_freshness(ts, ts, now=now, max_skew_seconds=bad)

    def test_pure_synthetic_valid_path_advisory_only(self):
        now = datetime.now(timezone.utc)
        board = {
            "snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "session-001",
            "timestamp_identified": True,
            "captured_at": now.isoformat(),
        }
        observations = {
            "board_snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "session-001",
            "timestamp_identified": True,
            "captured_at": (now - timedelta(seconds=10)).isoformat(),
            "same_board_state_confirmed": True,
        }
        result = synchronise_audit(board, observations)
        self.assertTrue(result["synchronised"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertIn("does not prove", result["warning"])
        # Inputs unmutated
        self.assertEqual(board["snapshot_id"], "sha256:" + "a" * 64)
        self.assertEqual(observations["same_board_state_confirmed"], True)

    def test_synchronise_bundle_non_dict_artifacts_not_synchronised(self):
        board = {
            "snapshot_id": "sha256:" + "a" * 64,
            "capture_session_id": "session-001",
            "timestamp_identified": True,
            "captured_at": "2026-11-23T10:00:00+00:00",
        }
        for bad in (None, [], "artifact", 42, True):
            with self.subTest(bad=bad):
                result = synchronise_bundle(board, bad, bad, bad, bad)
                self.assertFalse(result["synchronised"])
                self.assertFalse(result.get("planning_allowed_by_sync", True))
                self.assertFalse(result.get("game_taps_enabled", True))


if __name__ == "__main__":
    unittest.main()
