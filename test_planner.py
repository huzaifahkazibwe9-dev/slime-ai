import unittest
from game_state import GameState, Shooter
from planner import plan_next_move, plan_next_move_report


def make_state():
    state = GameState(
        board=[["red", "blue"], ["green", "red"]],
        level=39,
        shooters={
            "A": Shooter("A", "red", 20, accessible=True, bonded_ids=["B"]),
            "B": Shooter("B", "blue", 30, accessible=True, bonded_ids=["A"]),
            "C": Shooter("C", "green", 10, accessible=False),
        },
    )
    state.snapshot_id = "snap-39"
    state.shooter_capture_provenance_verified = True
    return state


def make_evidence():
    planning = {
        "level": 39,
        "planning_evidence_verified": True,
        "gameplay_verified": False,
        "game_taps_enabled": False,
        "actions_performed": False,
        "results": [
            {
                "position_id": "pA", "target_colour": "red",
                "planning_eligible": True, "geometrically_reachable": True,
                "ammunition_available": True,
                "ammunition_evidence_verified": True,
                "observed_ammo": 20,
                "exposed_matching_count": 2, "blockers": [],
            },
            {
                "position_id": "pB", "target_colour": "blue",
                "planning_eligible": True, "geometrically_reachable": True,
                "ammunition_available": True,
                "ammunition_evidence_verified": True,
                "observed_ammo": 30,
                "exposed_matching_count": 3, "blockers": [],
            },
        ],
    }

    identity = {
        "positions_checked": 8,
        "known_shooters": ["A", "B"],
        "timestamps_known": True,
        "identity_verified": True,
        "errors": [],
        "blockers": [],
    }

    candidate_checks = {
        key: True for key in (
            "four_sides_in_expected_order",
            "eight_observations_present",
            "two_candidate_tracks_supported",
            "candidate_pair_is_user_confirmed_bond",
            "timestamps_known",
            "identity_previously_verified",
            "current_snapshot_identified",
        )
    }

    tracks = {}
    for key, shooter, colour, position, ammo in (
        ("red", "A", "red", "pA", 20),
        ("blue", "B", "blue", "pB", 30),
    ):
        tracks[key] = {
            "candidate_shooter": shooter,
            "panel_colour": colour,
            "current_position_id": position,
            "candidate_supported": True,
            "ammo_non_increasing": True,
            "panel_colour_match": True,
            "observed_colour_consistent": True,
            "observations": [
                {"position_id": position, "colour": colour, "ammo": ammo}
            ],
        }

    candidates = {
        "identity_verified": True,
        "current_snapshot_id": "snap-39",
        "checks": candidate_checks,
        "tracks": tracks,
    }

    sync_checks = {
        key: True for key in (
            "board_snapshot_id_present",
            "observation_snapshot_id_present",
            "snapshot_ids_match",
            "board_session_present",
            "observation_session_present",
            "sessions_match",
            "same_state_explicitly_confirmed",
            "board_timestamp_identified",
            "observation_timestamp_identified",
        )
    }

    snapshot = {
        "synchronised": True,
        "planning_allowed_by_sync": True,
        "board_snapshot_id": "snap-39",
        "observation_board_snapshot_id": "snap-39",
        "checks": sync_checks,
    }

    return planning, identity, candidates, snapshot


def run_plan(evidence):
    return plan_next_move(make_state(), *evidence)


class PlannerEvidenceTests(unittest.TestCase):
    def test_complete_verified_evidence_accepts_group(self):
        self.assertEqual(run_plan(make_evidence()), ("A", "B"))

    def test_unbound_shooter_capture_rejected_even_with_other_verified_evidence(self):
        state = make_state()
        state.shooter_capture_provenance_verified = False
        self.assertIsNone(plan_next_move(state, *make_evidence()))

    def test_missing_shooter_capture_provenance_rejected(self):
        state = make_state()
        del state.shooter_capture_provenance_verified
        self.assertIsNone(plan_next_move(state, *make_evidence()))

    def test_missing_identity_audit_rejected(self):
        e = list(make_evidence())
        e[1] = None
        self.assertIsNone(run_plan(e))

    def test_identity_flag_false_rejected(self):
        e = list(make_evidence())
        e[1]["identity_verified"] = False
        self.assertIsNone(run_plan(e))

    def test_unknown_timestamps_rejected(self):
        e = list(make_evidence())
        e[1]["timestamps_known"] = False
        self.assertIsNone(run_plan(e))

    def test_identity_blocker_rejected(self):
        e = list(make_evidence())
        e[1]["blockers"] = ["TIMESTAMPS_UNKNOWN"]
        self.assertIsNone(run_plan(e))

    def test_candidate_report_unverified_rejected(self):
        e = list(make_evidence())
        e[2]["identity_verified"] = False
        self.assertIsNone(run_plan(e))

    def test_missing_current_position_rejected(self):
        e = list(make_evidence())
        del e[2]["tracks"]["red"]["current_position_id"]
        self.assertIsNone(run_plan(e))

    def test_duplicate_current_position_rejected(self):
        e = list(make_evidence())
        e[2]["tracks"]["blue"]["current_position_id"] = "pA"
        e[2]["tracks"]["blue"]["observations"][0]["position_id"] = "pA"
        self.assertIsNone(run_plan(e))

    def test_snapshot_not_synchronised_rejected(self):
        e = list(make_evidence())
        e[3]["synchronised"] = False
        self.assertIsNone(run_plan(e))

    def test_loaded_board_snapshot_mismatch_rejected(self):
        state = make_state()
        state.snapshot_id = "different-board"
        self.assertIsNone(plan_next_move(state, *make_evidence()))

    def test_loaded_board_snapshot_missing_rejected(self):
        state = make_state()
        del state.snapshot_id
        self.assertIsNone(plan_next_move(state, *make_evidence()))

    def test_snapshot_id_mismatch_rejected(self):
        e = list(make_evidence())
        e[3]["board_snapshot_id"] = "different"
        self.assertIsNone(run_plan(e))

    def test_snapshot_missing_check_rejected(self):
        e = list(make_evidence())
        e[3]["checks"]["same_state_explicitly_confirmed"] = False
        self.assertIsNone(run_plan(e))

    def test_unverified_planning_evidence_is_rejected(self):
        e = list(make_evidence())
        e[0]["planning_evidence_verified"] = False
        self.assertIsNone(run_plan(e))

    def test_verified_dry_run_plan_does_not_claim_gameplay(self):
        e = list(make_evidence())
        e[0]["gameplay_verified"] = False
        e[0]["game_taps_enabled"] = False
        self.assertEqual(run_plan(e), ("A", "B"))

    def test_fabricated_legacy_boolean_not_accepted(self):
        # Non-dict reports are rejected with TypeError (fail-closed).
        with self.assertRaises(TypeError):
            plan_next_move(
                make_state(), make_evidence()[0],
                {"pA": "A", "pB": "B"}, True,
            )

    def test_planning_blocker_rejected(self):
        e = list(make_evidence())
        e[0]["results"][0]["blockers"] = ["BOARD_NOT_SYNCED"]
        self.assertIsNone(run_plan(e))

    def test_ammunition_mismatch_rejected(self):
        e = list(make_evidence())
        e[0]["results"][0]["observed_ammo"] = 19
        self.assertIsNone(run_plan(e))

    def test_boolean_shooter_ammunition_is_rejected(self):
        state = make_state()
        state.shooters["A"].ammo = True
        self.assertTrue(state.validate())
        self.assertIsNone(plan_next_move(state, *make_evidence()))

    def test_unverified_ammunition_evidence_rejected(self):
        e = list(make_evidence())
        e[0]["results"][0]["ammunition_evidence_verified"] = False
        self.assertIsNone(run_plan(e))


class ShooterRotationProgressValidationTests(unittest.TestCase):
    def test_rotation_progress_rejects_boolean_and_non_numeric_values(self):
        for value in (True, False, "0.5", None):
            with self.subTest(value=value):
                shooter = Shooter("S", "red", 1, rotation_progress=value)
                self.assertFalse(shooter.valid())

    def test_rotation_progress_rejects_non_finite_values(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                shooter = Shooter("S", "red", 1, rotation_progress=value)
                self.assertFalse(shooter.valid())

    def test_rotation_progress_accepts_finite_numeric_range(self):
        for value in (0, 0.0, 0.5, 0.999):
            with self.subTest(value=value):
                shooter = Shooter("S", "red", 1, rotation_progress=value)
                self.assertTrue(shooter.valid())

if __name__ == "__main__":
    unittest.main()


class PlanNextMoveTypeValidationTests(unittest.TestCase):
    def test_rejects_non_gamestate(self):
        with self.assertRaises(TypeError):
            plan_next_move(None)
        with self.assertRaises(TypeError):
            plan_next_move({"board": []})
        with self.assertRaises(TypeError):
            plan_next_move("not-a-state")

    def test_rejects_non_dict_reports(self):
        state = make_state()
        for bad in ([], "bad", 42, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    plan_next_move(state, planning_report=bad)
                with self.assertRaises(TypeError):
                    plan_next_move(state, identity_audit=bad)
                with self.assertRaises(TypeError):
                    plan_next_move(state, candidate_report=bad)
                with self.assertRaises(TypeError):
                    plan_next_move(state, snapshot_report=bad)

    def test_accepts_none_reports(self):
        state = make_state()
        # None reports are valid inputs; the function returns None because
        # evidence is incomplete (fail-closed, no recommended group).
        self.assertIsNone(plan_next_move(state))
        self.assertIsNone(
            plan_next_move(
                state,
                planning_report=None,
                identity_audit=None,
                candidate_report=None,
                snapshot_report=None,
            )
        )


class PlanNextMoveReportTests(unittest.TestCase):
    def test_valid_synthetic_returns_ok_with_group(self):
        planning, identity, candidates, snapshot = make_evidence()
        report = plan_next_move_report(
            make_state(),
            planning_report=planning,
            identity_audit=identity,
            candidate_report=candidates,
            snapshot_report=snapshot,
        )
        self.assertTrue(report["ok"])
        self.assertEqual(report["result"], ("A", "B"))
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_valid_incomplete_evidence_returns_ok_none(self):
        report = plan_next_move_report(make_state())
        self.assertTrue(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsNone(report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_typeerror_on_non_gamestate_surfaces_as_ok_false(self):
        report = plan_next_move_report(None)
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIsNotNone(report["error"])
        self.assertIn("GameState", report["error"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_verified"])

    def test_typeerror_on_bad_report_type_surfaces_as_ok_false(self):
        state = make_state()
        report = plan_next_move_report(state, planning_report="not-a-dict")
        self.assertFalse(report["ok"])
        self.assertIsNone(report["result"])
        self.assertIn("planning_report", report["error"])
        self.assertFalse(report["game_taps_enabled"])

    def test_flags_present_on_error_and_success(self):
        for bad in (None, {"board": []}, "bad"):
            report = plan_next_move_report(bad)
            self.assertIn("game_taps_enabled", report)
            self.assertIn("live_execution_allowed", report)
            self.assertIn("gameplay_verified", report)
            self.assertFalse(report["game_taps_enabled"])
            self.assertFalse(report["live_execution_allowed"])
            self.assertFalse(report["gameplay_verified"])

    def test_does_not_mutate_inputs(self):
        state = make_state()
        original_board = [row[:] for row in state.board]
        original_snapshot = state.snapshot_id
        planning, identity, candidates, snapshot = make_evidence()
        planning_copy = dict(planning)
        report = plan_next_move_report(
            state,
            planning_report=planning,
            identity_audit=identity,
            candidate_report=candidates,
            snapshot_report=snapshot,
        )
        self.assertTrue(report["ok"])
        self.assertEqual(state.board, original_board)
        self.assertEqual(state.snapshot_id, original_snapshot)
        self.assertEqual(planning, planning_copy)
