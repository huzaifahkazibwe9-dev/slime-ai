"""Synthetic regression confirming safety flags remain disabled across core modules.

No private fixtures, no filesystem access beyond imports, no gameplay taps.
"""
import unittest


class SafetyFlagsRegressionTest(unittest.TestCase):
    def test_core_modules_keep_taps_disabled(self):
        import main
        import planning_gate
        import powerup_planner
        import command_dispatcher
        import readiness_coordinator

        self.assertFalse(main.GAME_TAPS_ENABLED)
        # These modules do not define a top-level GAME_TAPS_ENABLED; absence is safe.
        self.assertFalse(getattr(planning_gate, "GAME_TAPS_ENABLED", False))
        self.assertFalse(getattr(powerup_planner, "GAME_TAPS_ENABLED", False))
        self.assertFalse(command_dispatcher.TAP_ENABLED)
        self.assertFalse(getattr(readiness_coordinator, "GAME_TAPS_ENABLED", False))

        # Ensure no module claims verification when the attribute exists.
        self.assertFalse(getattr(planning_gate, "GAMEPLAY_VERIFIED", False))
        self.assertFalse(getattr(powerup_planner, "GAMEPLAY_VERIFIED", False))

    def test_additional_modules_keep_taps_disabled(self):
        """Confirm additional advisory modules do not enable taps or claim verification.
        In-memory only; no private fixtures or live actions.
        """
        import orchestration
        import evidence_coordinator
        import conveyor_simulator
        import firing_simulator
        import reachability_auditor

        self.assertFalse(getattr(orchestration, "GAME_TAPS_ENABLED", False))
        self.assertFalse(getattr(evidence_coordinator, "GAME_TAPS_ENABLED", False))
        self.assertFalse(getattr(conveyor_simulator, "GAME_TAPS_ENABLED", False))
        self.assertFalse(getattr(firing_simulator, "GAME_TAPS_ENABLED", False))
        self.assertFalse(getattr(reachability_auditor, "GAME_TAPS_ENABLED", False))

        # No module should claim gameplay verification by default
        for mod in (orchestration, evidence_coordinator, conveyor_simulator,
                    firing_simulator, reachability_auditor):
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))

    def test_report_producing_modules_keep_taps_disabled(self):
        """Confirm further advisory/report modules keep taps disabled and do not claim verification.
        In-memory only; no private fixtures.
        """
        import colour_mapping_auditor
        import conveyor_consistency_auditor
        import conveyor_identity_matcher
        import conveyor_timeline
        import firing_observation
        import occupancy_mask
        import screenshot_diff
        import shooter_detector
        import shooter_order_planner
        import vision_validator

        modules = (
            colour_mapping_auditor,
            conveyor_consistency_auditor,
            conveyor_identity_matcher,
            conveyor_timeline,
            firing_observation,
            occupancy_mask,
            screenshot_diff,
            shooter_detector,
            shooter_order_planner,
            vision_validator,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))

    def test_ammo_reconciliation_and_edge_confidence_keep_advisory_only(self):
        """Confirm ammo reconciliation and edge confidence remain advisory.

        Synthetic in-memory only. No private fixtures. Never enables taps
        or claims verification without explicit human confirmation.
        """
        import ammo_reconciliation
        import edge_confidence

        # Ammo observation without user confirmation is never verified
        obs = {
            "capture_session_id": "s1",
            "board_snapshot_id": "sha256:" + "a" * 64,
            "observed_at": "2026-12-09T00:00:00+00:00",
            "position_id": "p1",
            "ammo_verified_by_user": False,
        }
        result = ammo_reconciliation.validate_ammo_observation("p1", 5, obs)
        self.assertFalse(result["verified"])
        self.assertFalse(result.get("game_taps_enabled", False))

        # Edge confidence on synthetic board keeps verification flags false
        board = [["red", "blue"], ["green", "yellow"]]
        report = edge_confidence.analyze_board(board)
        self.assertFalse(report["tile_removals_verified"])
        self.assertFalse(report["board_transition_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertTrue(report["all_cells_preserved"])


if __name__ == "__main__":
    unittest.main()
