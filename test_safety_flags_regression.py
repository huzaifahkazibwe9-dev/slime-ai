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
        In-memory only; no private fixtures or live actions.
        """
        import region_graph
        import color_topology
        import annotation_validator
        import screenshot_ingestor
        import controller

        modules = (
            region_graph,
            color_topology,
            annotation_validator,
            screenshot_ingestor,
            controller,
        )

        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "TAP_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))

    def test_geometry_and_observation_modules_keep_taps_disabled(self):
        """Confirm geometry, observation, and capture modules keep taps disabled.
        In-memory only; no private fixtures or live actions.
        """
        import geometry_validation
        import identity_tracker
        import observation_pipeline
        import capture_pipeline
        import board_loader

        modules = (
            geometry_validation,
            identity_tracker,
            observation_pipeline,
            capture_pipeline,
            board_loader,
        )

        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "TAP_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))


    def test_additional_advisory_modules_keep_taps_disabled(self):
        """Confirm further advisory modules keep taps disabled and do not claim verification.
        In-memory only; no private fixtures or live actions.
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
            self.assertFalse(getattr(mod, "TAP_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))


    def test_pure_advisory_modules_keep_taps_disabled(self):
        """Confirm pure advisory/simulation modules keep taps disabled.
        In-memory only; no private fixtures or live actions.
        """
        import ammo_reconciliation
        import board_transition_auditor
        import bonded_group_simulator
        import color_components
        import color_matcher
        import decision_planner
        import dynamic_board_simulator
        import edge_change_guard
        import edge_confidence
        import firing_evaluator

        modules = (
            ammo_reconciliation,
            board_transition_auditor,
            bonded_group_simulator,
            color_components,
            color_matcher,
            decision_planner,
            dynamic_board_simulator,
            edge_change_guard,
            edge_confidence,
            firing_evaluator,
        )

        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "TAP_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))



    def test_pure_advisory_planners_and_auditors_keep_taps_disabled(self):
        """Confirm pure advisory planners, auditors, and managers keep taps disabled.
        In-memory only; no private fixtures or live actions.
        """
        import resource_manager
        import stable_core_auditor
        import storage_rule_audit
        import reachability_confidence
        import powerups
        import planner
        import capacity_aware_evolving_planner
        import evolving_board_planner
        import multi_batch_planner
        import multi_batch_candidate_planner

        modules = (
            resource_manager,
            stable_core_auditor,
            storage_rule_audit,
            reachability_confidence,
            powerups,
            planner,
            capacity_aware_evolving_planner,
            evolving_board_planner,
            multi_batch_planner,
            multi_batch_candidate_planner,
        )

        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "TAP_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "live_execution_allowed", False))

    def test_core_engine_and_solver_modules_keep_taps_disabled(self):
        """Confirm core engine, solver, and transition modules keep taps disabled.
        In-memory only; no private fixtures or live actions.
        """
        import execution_engine
        import solver
        import game_state
        import persistent_transition
        import snapshot_sync
        import readiness_coordinator

        modules = (
            execution_engine,
            solver,
            game_state,
            persistent_transition,
            snapshot_sync,
            readiness_coordinator,
        )

        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "TAP_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "live_execution_allowed", False))


    def test_remaining_advisory_and_utility_modules_keep_taps_disabled(self):
        """Confirm remaining advisory, utility, and vision modules keep taps disabled.
        In-memory only; no private fixtures or live actions.
        """
        import accessibility_auditor
        import accessibility_utils
        import calibrate_shooter_panel
        import capture_provenance
        import dynamic_multi_batch
        import firing_adapter
        import geometry_adapter
        import learner
        import rgb_transition_audit
        import sequential_firing_simulator
        import screenshot_observation_loader
        import shooter_loader
        import vision

        modules = (
            accessibility_auditor,
            accessibility_utils,
            calibrate_shooter_panel,
            capture_provenance,
            dynamic_multi_batch,
            firing_adapter,
            geometry_adapter,
            learner,
            rgb_transition_audit,
            sequential_firing_simulator,
            screenshot_observation_loader,
            shooter_loader,
            vision,
        )

        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "TAP_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "live_execution_allowed", False))


    def test_geometry_lane_and_loader_modules_keep_taps_disabled(self):
        """Confirm geometry, lane mapper, observation audit, and level loader keep taps disabled.
        In-memory only; no private fixtures or live actions.
        """
        import conveyor_geometry
        import level_loader
        import observation_region_audit
        import region_lane_mapper

        modules = (
            conveyor_geometry,
            level_loader,
            observation_region_audit,
            region_lane_mapper,
        )

        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "TAP_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "live_execution_allowed", False))


if __name__ == "__main__":
    unittest.main()
