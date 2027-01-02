"""Tests for the evidence-based readiness coordinator."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import readiness_coordinator as readiness


def make_state(*, width=35, height=35, remaining_pixels=1225,
               valid=True, mappings_verified=False, accessible=0):
    board = [["red"] * width for _ in range(height)]
    if remaining_pixels != width * height:
        # Punch a hole if needed to reduce count
        if remaining_pixels < width * height:
            board[0][0] = None
    from game_state import GameState, Shooter
    state = GameState(board=board)
    state.colour_mappings_verified = mappings_verified
    # For accessible count, add dummy shooters if needed
    for i in range(accessible):
        s = Shooter(id=f"s{i}", color="red", ammo=1, accessible=True)
        state.shooters[s.id] = s
    if not valid:
        board[0][1] = 123  # invalid colour label to force validation error
        # Force validation error by making board irregular? or override
        # Simpler: patch later or accept that validate is real
        pass
    return state


class ReadinessAssessTests(unittest.TestCase):
    def complete_evidence(self):
        return (
            {"initial_occupancy_user_confirmed": True,
             "colour_classification_verified": True,
             "shooter_capture_provenance_verified": True},
            {"shooters": [{"id": "s1"}],
             "timing_calibrated_to_game": True, "verified_by_user": True},
            {"identity_verified": True},
            {"actual_firing_verified": True},
        )

    def test_valid_board_is_diagnostic_ready(self):
        result = readiness.assess(make_state(), {}, {}, {}, {})
        self.assertTrue(result["diagnostic_ready"])
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["autonomous_play_ready"])

    def test_wrong_dimensions_block_diagnostic_readiness(self):
        result = readiness.assess(make_state(width=34), {}, {}, {}, {})
        self.assertFalse(result["diagnostic_ready"])
        self.assertFalse(result["checks"]["board_dimensions_35x35"])

    def test_missing_tile_blocks_diagnostic_readiness(self):
        result = readiness.assess(
            make_state(remaining_pixels=1224), {}, {}, {}, {}
        )
        self.assertFalse(result["diagnostic_ready"])
        self.assertFalse(
            result["checks"]["all_1225_starting_tiles_preserved"]
        )

    def test_invalid_state_blocks_diagnostic_readiness(self):
        result = readiness.assess(make_state(valid=False), {}, {}, {}, {})
        self.assertFalse(result["diagnostic_ready"])
        self.assertFalse(result["checks"]["game_state_valid"])
        self.assertTrue(result["validation_errors"])

    def test_evidence_checks_are_independent(self):
        audit, calibration, identity, firing = self.complete_evidence()
        state = make_state(mappings_verified=True, accessible=1)
        result = readiness.assess(
            state, audit, calibration, identity, firing
        )
        self.assertTrue(result["checks"]["initial_occupancy_user_confirmed"])
        self.assertTrue(result["checks"]["colour_classification_verified"])
        self.assertTrue(result["checks"]["colour_mappings_gameplay_verified"])
        self.assertTrue(result["checks"]["at_least_one_accessible_shooter"])
        self.assertTrue(result["checks"]["conveyor_calibration_present"])
        self.assertTrue(result["checks"]["conveyor_timing_calibrated"])
        self.assertTrue(result["checks"]["physical_shooter_identity_verified"])
        self.assertTrue(result["checks"]["actual_firing_verified"])

    def test_missing_evidence_stays_pending(self):
        result = readiness.assess(make_state(), {}, {}, {}, {})
        self.assertFalse(
            result["checks"]["initial_occupancy_user_confirmed"]
        )
        self.assertFalse(
            result["checks"]["physical_shooter_identity_verified"]
        )
        self.assertFalse(result["checks"]["conveyor_timing_calibrated"])

        self.assertFalse(result["checks"]["actual_firing_verified"])

    def test_unverified_identity_and_firing_do_not_pass(self):
        result = readiness.assess(
            make_state(accessible=1),
            {"initial_occupancy_user_confirmed": True,
             "colour_classification_verified": True},
            {"shooters": [{"id": "s1"}]},
            {"identity_verified": False},
            {"actual_firing_verified": False},
        )
        self.assertFalse(
            result["checks"]["physical_shooter_identity_verified"]
        )
        self.assertFalse(result["checks"]["actual_firing_verified"])

    def test_shooter_calibration_without_timing_confirmation_is_insufficient(self):
        result = readiness.assess(
            make_state(),
            {},
            {"shooters": [{"id": "s1"}], "verified_by_user": True},
            {},
            {},
        )
        self.assertTrue(result["checks"]["conveyor_calibration_present"])
        self.assertFalse(result["checks"]["conveyor_timing_calibrated"])

    def test_gameplay_never_becomes_ready_from_evidence_flags(self):
        audit, calibration, identity, firing = self.complete_evidence()
        result = readiness.assess(
            make_state(mappings_verified=True, accessible=1),
            audit, calibration, identity, firing
        )
        evidence_checks = {
            key: value for key, value in result["checks"].items()
            if key not in {
                "live_execution_path_implemented",
                "live_gameplay_validation_complete",
                "explicit_live_execution_opt_in",
            }
        }
        self.assertTrue(all(evidence_checks.values()))
        self.assertFalse(result["checks"]["live_execution_path_implemented"])
        self.assertFalse(result["checks"]["live_gameplay_validation_complete"])
        self.assertFalse(result["checks"]["explicit_live_execution_opt_in"])
        self.assertEqual(
            result["live_execution_blockers"],
            [
                "live_execution_path_implemented",
                "live_gameplay_validation_complete",
                "explicit_live_execution_opt_in",
            ],
        )
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertFalse(result["autonomous_play_ready"])


class ReadinessPlannerIntegrationTests(unittest.TestCase):
    def test_matching_bundle_still_blocks_without_shooter_capture_provenance(self):
        reports = {
            "conveyor_calibration.json": {},
            "identity_audit_report.json": {},
            "firing_observations.json": {},
            "planning_gate_latest.json": {},
            "conveyor_identity_candidates.json": {},
            "snapshot_sync_report.json": {
                "synchronised": True,
                "planning_allowed_by_sync": True,
            },
        }
        valid_bundle = {
            "synchronised": True,
            "planning_allowed_by_sync": True,
        }
        passed_gate = {"evidence_gate_passed": True}
        with tempfile.TemporaryDirectory() as directory:
            with (
                patch.object(readiness, "DATA", Path(directory)),
                patch.object(readiness, "REPORT", Path(directory) / "readiness_report.json"),
                patch.object(readiness, "load_level",
                             return_value=(make_state(), {
                                 "shooter_capture_provenance_verified": False
                             })),
                patch.object(readiness, "read_json",
                             side_effect=lambda name, default=None:
                             reports.get(name, default)),
                patch.object(readiness, "learning_summary",
                             return_value={"available": False,
                                           "gameplay_records": 0}),
                patch("snapshot_sync.synchronise_bundle",
                      return_value=valid_bundle),
                patch("orchestration.evidence_status",
                      return_value=passed_gate),
                patch.object(readiness, "plan_next_move",
                             return_value=None) as planner,
            ):
                readiness.main(observation_path="board.json",
                               shooter_path="shooters.json")

            planner.assert_not_called()
            report = json.loads(
                (Path(directory) / "readiness_report.json").read_text()
            )
            self.assertFalse(report["shooter_capture_provenance_verified"])
            self.assertIsNone(report["planner_candidate"])

    def test_missing_capture_bundle_blocks_readiness_planner(self):
        reports = {
            "conveyor_calibration.json": {"timing_calibrated_to_game": True},
            "identity_audit_report.json": {"identity_verified": True},
            "firing_observations.json": {"actual_firing_verified": True},
            "planning_gate_latest.json": {"report": "planning"},
            "conveyor_identity_candidates.json": {"report": "candidates"},
            "snapshot_sync_report.json": {
                "synchronised": True,
                "planning_allowed_by_sync": True,
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            with (
                patch.object(readiness, "DATA", Path(directory)),
                patch.object(readiness, "REPORT", Path(directory) / "readiness_report.json"),
                patch.object(readiness, "load_level",
                             return_value=(make_state(), {})),
                patch.object(readiness, "read_json",
                             side_effect=lambda name, default=None:
                             reports.get(name, default)),
                patch.object(readiness, "learning_summary",
                             return_value={"available": False,
                                           "gameplay_records": 0}),
                patch.object(readiness, "plan_next_move",
                             return_value=None) as planner,
            ):
                readiness.main(observation_path="board.json",
                               shooter_path="shooters.json")

            planner.assert_not_called()
            report = json.loads(
                (Path(directory) / "readiness_report.json").read_text()
            )
            self.assertFalse(
                report["planning_evidence_gate"]["evidence_gate_passed"]
            )
            self.assertFalse(
                report["evidence_bundle_synchronisation"]["synchronised"]
            )
            self.assertIsNone(report["planner_candidate"])


class LearningSummaryTests(unittest.TestCase):
    def test_missing_database_is_reported_without_creation(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(readiness, "DATA", Path(directory)):
                result = readiness.learning_summary()
            self.assertEqual(
                result, {"available": False, "gameplay_records": 0}
            )
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_database_without_observations_table_is_safe(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            connection = sqlite3.connect(data / "learning.db")
            connection.execute("CREATE TABLE other_table (id INTEGER)")
            connection.commit()
            connection.close()
            with patch.object(readiness, "DATA", data):
                result = readiness.learning_summary()
        self.assertTrue(result["available"])
        self.assertEqual(result["gameplay_records"], 0)
        self.assertIn("note", result)

    def test_gameplay_record_count_is_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            connection = sqlite3.connect(data / "learning.db")
            connection.execute(
                "CREATE TABLE observations "
                "(id INTEGER PRIMARY KEY, source TEXT)"
            )
            connection.executemany(
                "INSERT INTO observations(source) VALUES (?)",
                [("gameplay",), ("synthetic",), ("gameplay",)],
            )
            connection.commit()
            connection.close()

            with patch.object(readiness, "DATA", data):
                result = readiness.learning_summary()

            self.assertEqual(
                result, {"available": True, "gameplay_records": 2}
            )
            connection = sqlite3.connect(data / "learning.db")
            count = connection.execute(
                "SELECT COUNT(*) FROM observations"
            ).fetchone()[0]
            connection.close()
            self.assertEqual(count, 3)


if __name__ == "__main__":
    unittest.main()


class ReadinessTypeErrorTests(unittest.TestCase):
    def test_non_gamestate_raises(self):
        with self.assertRaises(TypeError):
            readiness.assess(None, {}, {}, {}, {})
        with self.assertRaises(TypeError):
            readiness.assess("not a state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            readiness.assess(object(), {}, {}, {}, {})

    def test_non_dict_reports_raise(self):
        state = make_state()
        for bad in (None, [], "str", 1, True):
            with self.assertRaises(TypeError):
                readiness.assess(state, bad, {}, {}, {})
            with self.assertRaises(TypeError):
                readiness.assess(state, {}, bad, {}, {})
            with self.assertRaises(TypeError):
                readiness.assess(state, {}, {}, bad, {})
            with self.assertRaises(TypeError):
                readiness.assess(state, {}, {}, {}, bad)
