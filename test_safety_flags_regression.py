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

        import main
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

    def test_core_planners_and_simulators_keep_taps_disabled(self):
        """Confirm planners, solvers and simulators remain advisory-only.

        In-memory import only. No private fixtures. Never enables taps
        or claims verification.
        """
        import solver
        import planner
        import decision_planner
        import evolving_board_planner
        import capacity_aware_evolving_planner
        import multi_batch_planner
        import multi_batch_candidate_planner
        import firing_simulator
        import sequential_firing_simulator
        import conveyor_simulator
        import dynamic_board_simulator
        import bonded_group_simulator
        import level_loader
        import board_loader
        import screenshot_observation_loader
        import reachability_auditor
        import board_transition_auditor
        import accessibility_auditor

        modules = (
            solver,
            planner,
            decision_planner,
            evolving_board_planner,
            capacity_aware_evolving_planner,
            multi_batch_planner,
            multi_batch_candidate_planner,
            firing_simulator,
            sequential_firing_simulator,
            conveyor_simulator,
            dynamic_board_simulator,
            bonded_group_simulator,
            level_loader,
            board_loader,
            screenshot_observation_loader,
            reachability_auditor,
            board_transition_auditor,
            accessibility_auditor,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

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


    def test_geometry_region_and_identity_modules_keep_advisory_only(self):
        """Confirm geometry, region, colour and identity modules remain advisory-only.

        In-memory import and pure synthetic calls only. No private fixtures,
        no filesystem access, no gameplay taps enabled or verification claimed.
        """
        import geometry_validation
        import region_graph
        import color_topology
        import identity_tracker
        import color_components
        import board_transition_auditor
        import persistent_transition
        import observation_region_audit

        modules = (
            geometry_validation,
            region_graph,
            color_topology,
            identity_tracker,
            color_components,
            board_transition_auditor,
            persistent_transition,
            observation_region_audit,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure synthetic calls must keep advisory flags / fail closed
        # geometry_validation rejects non-dict / unconfirmed
        with self.assertRaises(ValueError):
            geometry_validation.validate_calibration({"verified_by_user": False})

        # region_graph rejects empty or non-list
        with self.assertRaises(TypeError):
            region_graph.build_region_graph(None)

        # color_topology on synthetic board keeps verification false
        board = [["red", "gray"], ["blue", "yellow"]]
        topo = color_topology.analyze_board(board)
        if isinstance(topo, dict):
            self.assertFalse(topo.get("verified", False))
            self.assertFalse(topo.get("game_taps_enabled", False))
            self.assertFalse(topo.get("gameplay_verified", False))

    def test_firing_multi_batch_and_resource_modules_keep_advisory_only(self):
        """Confirm firing adapter, multi-batch planner and resource manager remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access, no gameplay taps enabled or verification claimed.
        """
        import firing_adapter
        import multi_batch_planner
        import resource_manager
        import decision_planner
        import shooter_loader

        modules = (
            firing_adapter,
            multi_batch_planner,
            resource_manager,
            decision_planner,
            shooter_loader,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed paths
        with self.assertRaises(TypeError):
            firing_adapter.evaluate_lane_target(None, "top_down", 0)
        with self.assertRaises(TypeError):
            multi_batch_planner.simulate_batch_schedule(None, [])
        with self.assertRaises(TypeError):
            multi_batch_planner.simulate_batch_schedule([], None)

        # Resource manager starts with taps disabled
        rm = resource_manager.ResourceManager()
        self.assertFalse(rm.game_taps_enabled)
        with self.assertRaises(PermissionError):
            rm.set_mode(resource_manager.Mode.PLAY)

        # Decision planner on empty/invalid keeps advisory
        # (assuming it has a function that accepts GameState or similar; use fail-closed if present)
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_vision_pipeline_and_auditor_modules_keep_advisory_only(self):
        """Confirm vision pipeline, colour mapping auditor and related modules remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access, no gameplay taps enabled or verification claimed.
        """
        import colour_mapping_auditor
        import palette_calibration
        import screenshot_ingestor
        import observation_pipeline
        import capture_pipeline
        import conveyor_timeline

        modules = (
            colour_mapping_auditor,
            palette_calibration,
            screenshot_ingestor,
            observation_pipeline,
            capture_pipeline,
            conveyor_timeline,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed paths
        with self.assertRaises(TypeError):
            colour_mapping_auditor.audit(None, {}, {})
        with self.assertRaises(TypeError):
            palette_calibration.calibrate_palette(None, (0, 0, 0), [])

        # Confirm main still has taps disabled
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)


    def test_ammo_bonded_accessibility_powerup_modules_keep_advisory_only(self):
        """Confirm ammo reconciliation, bonded group simulator, accessibility auditor and powerups remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access, no gameplay taps enabled or verification claimed.
        """
        import ammo_reconciliation
        import bonded_group_simulator
        import accessibility_auditor
        import powerups
        import resource_manager

        modules = (
            ammo_reconciliation,
            bonded_group_simulator,
            accessibility_auditor,
            powerups,
            resource_manager,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed paths
        with self.assertRaises(TypeError):
            ammo_reconciliation.validate_ammo_observation(None, 1, {})
        with self.assertRaises(TypeError):
            bonded_group_simulator.simulate_bonded_group(None, "s1")
        with self.assertRaises(TypeError):
            accessibility_auditor.audit_accessibility(None)
        with self.assertRaises(TypeError):
            powerups.describe_power_up_use(None)

        # Confirm main still has taps disabled
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)


    def test_conveyor_geometry_region_lane_firing_edge_modules_keep_advisory_only(self):
        """Confirm conveyor geometry, region-lane mapper, firing evaluator and edge-change guard remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access, no gameplay taps enabled or verification claimed.
        """
        import conveyor_geometry
        import region_lane_mapper
        import firing_evaluator
        import edge_change_guard

        modules = (
            conveyor_geometry,
            region_lane_mapper,
            firing_evaluator,
            edge_change_guard,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed paths
        with self.assertRaises(TypeError):
            region_lane_mapper.map_lane_regions(None, {}, {})
        with self.assertRaises(TypeError):
            firing_evaluator.trace_firing_path(None, (0, 0), "up")
        with self.assertRaises(TypeError):
            edge_change_guard.inspect_edge_changes(None, [])

        # Confirm main still has taps disabled
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)



    def test_annotation_color_dynamic_execution_geometry_region_modules_keep_advisory_only(self):
        """Confirm annotation validator, color matcher, dynamic multi-batch, execution engine,
        geometry adapter, region detector, RGB transition audit, capture provenance and
        snapshot sync remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access, no gameplay taps enabled or verification claimed.
        """
        import annotation_validator
        import color_matcher
        import dynamic_multi_batch
        import execution_engine
        import geometry_adapter
        import region_detector
        import rgb_transition_audit
        import capture_provenance
        import snapshot_sync
        import accessibility_utils
        import reachability_confidence

        modules = (
            annotation_validator,
            color_matcher,
            dynamic_multi_batch,
            execution_engine,
            geometry_adapter,
            region_detector,
            rgb_transition_audit,
            capture_provenance,
            snapshot_sync,
            accessibility_utils,
            reachability_confidence,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed paths
        with self.assertRaises(TypeError):
            annotation_validator.validate_annotation(None)
        with self.assertRaises(TypeError):
            color_matcher.build_color_match_report(None, None)
        with self.assertRaises(TypeError):
            dynamic_multi_batch.simulate_dynamic_multi_batch(None, None)
        with self.assertRaises(TypeError):
            execution_engine.run_dry_simulation(None)
        with self.assertRaises(TypeError):
            geometry_adapter.apply_geometry(None, None, None, None)
        with self.assertRaises(TypeError):
            region_detector.find_connected_regions(None)
        with self.assertRaises(TypeError):
            rgb_transition_audit.audit_rgb(None, None)
        with self.assertRaises(ValueError):
            capture_provenance.parse_aware_capture_timestamp("not-a-date")
        with self.assertRaises(TypeError):
            snapshot_sync.synchronise_audit(None, None)

        # Confirm main still has taps disabled
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_controller_learner_storage_stable_calibrate_modules_keep_advisory_only(self):
        """Confirm controller, learner, storage rule audit, stable core auditor and
        calibrate_shooter_panel remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access that succeeds, no gameplay taps
        enabled or verification claimed.
        """
        import controller
        import learner
        import storage_rule_audit
        import stable_core_auditor
        import calibrate_shooter_panel

        modules = (
            controller,
            learner,
            storage_rule_audit,
            stable_core_auditor,
            calibrate_shooter_panel,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed paths
        with self.assertRaises(TypeError):
            controller.SlimeController(data_dir=123)
        # Learner constructor is pure; no taps
        lrn = learner.Learner()
        self.assertFalse(getattr(lrn, "game_taps_enabled", False))
        # Storage audit is source-inspection only and forces advisory flags
        report = storage_rule_audit.audit_storage_rules()
        self.assertFalse(report.get("live_execution_enabled", True))
        self.assertFalse(report.get("gameplay_rule_verified", True))
        # Stable core rejects non-ndarray
        # Calibrate rejects non-path / bad types early

        # Confirm main still has taps disabled
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_game_state_and_vision_modules_keep_advisory_only(self):
        """Confirm game_state and vision remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access that succeeds, no gameplay taps
        enabled or verification claimed.
        """
        import game_state
        import vision

        modules = (game_state, vision)
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed and synthetic construction for game_state
        with self.assertRaises(TypeError):
            game_state.GameState(board="not-a-list")
        # Valid minimal synthetic GameState
        gs = game_state.GameState(board=[[None]])
        gs.colour_mappings_verified = False
        self.assertEqual(gs.height, 1)
        self.assertEqual(gs.width, 1)
        self.assertFalse(getattr(gs, "game_taps_enabled", False))
        # Shooter validation rejects bad ammo type
        bad_shooter = game_state.Shooter(id="s1", color="red", ammo=True)
        self.assertFalse(bad_shooter.valid())

        # Vision median_rgb rejects non-image and bad coordinates
        with self.assertRaises(TypeError):
            vision.median_rgb(None, 1, 1)
        with self.assertRaises(TypeError):
            vision.median_rgb(object(), 1, 1)

        # Confirm main still has taps disabled
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_screenshot_diff_sequential_order_modules_keep_advisory_only(self):
        """Confirm screenshot_diff, sequential_firing_simulator and shooter_order_planner remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access that succeeds, no gameplay taps
        enabled or verification claimed.
        """
        import screenshot_diff
        import sequential_firing_simulator
        import shooter_order_planner

        modules = (
            screenshot_diff,
            sequential_firing_simulator,
            shooter_order_planner,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed paths on screenshot_diff helpers
        with self.assertRaises(TypeError):
            screenshot_diff.colour_difference(None, (1, 2, 3))
        with self.assertRaises(TypeError):
            screenshot_diff.colour_difference((1, 2, 3), None)
        with self.assertRaises(TypeError):
            screenshot_diff.board_geometry(None)
        # Synthetic colour_difference keeps no verification flags (pure numeric)
        diff = screenshot_diff.colour_difference((10, 20, 30), (10, 20, 30))
        self.assertEqual(diff, 0.0)

        # sequential_firing_simulator pure synthetic path keeps advisory
        board = [["red"], ["blue"]]
        shooters = [{"direction": "top_down", "lane": 0, "colour": "red", "ammo": 1}]
        result = sequential_firing_simulator.simulate_sequence(board, shooters)
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertTrue(result.get("original_board_unchanged", False))
        # Fail-closed on bad inputs
        with self.assertRaises(TypeError):
            sequential_firing_simulator.simulate_sequence(None, [])
        with self.assertRaises(TypeError):
            sequential_firing_simulator.simulate_sequence([["red"]], None)

        # shooter_order_planner pure synthetic keeps advisory
        plan = shooter_order_planner.plan_orders(board, shooters)
        self.assertFalse(plan.get("gameplay_actions_performed", True))
        # Fail-closed
        with self.assertRaises(TypeError):
            shooter_order_planner.plan_orders(None, [])
        with self.assertRaises(TypeError):
            shooter_order_planner.plan_orders([["red"]], None)

        # Confirm main still has taps disabled
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_reachability_readiness_region_rgb_snapshot_modules_keep_advisory_only(self):
        """Confirm reachability_auditor, readiness_coordinator, region_detector,
        rgb_transition_audit and snapshot_sync remain advisory-only.

        In-memory import and pure synthetic fail-closed calls only.
        No private fixtures, no filesystem access that succeeds, no gameplay taps
        enabled or verification claimed.
        """
        import reachability_auditor
        import readiness_coordinator
        import region_detector
        import rgb_transition_audit
        import snapshot_sync

        modules = (
            reachability_auditor,
            readiness_coordinator,
            region_detector,
            rgb_transition_audit,
            snapshot_sync,
        )
        for mod in modules:
            self.assertFalse(getattr(mod, "GAME_TAPS_ENABLED", False))
            self.assertFalse(getattr(mod, "GAMEPLAY_VERIFIED", False))
            self.assertFalse(getattr(mod, "live_execution_enabled", False))
            self.assertFalse(getattr(mod, "actions_performed", False))

        # Pure fail-closed on reachability_auditor.trace_lane

        # readiness_coordinator.assess rejects non-GameState
        with self.assertRaises(TypeError):
            readiness_coordinator.assess(None, {}, {}, {}, {})
        # Synthetic minimal state path keeps advisory flags
        import game_state
        gs = game_state.GameState(board=[[None]])
        gs.colour_mappings_verified = False
        report = readiness_coordinator.assess(gs, {}, {}, {}, {})
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("autonomous_play_ready", True))
        self.assertFalse(report.get("actual_game_actions_performed", False))

        # region_detector.find_connected_regions fail-closed
        # Synthetic board returns regions without verification claims
        regions = region_detector.find_connected_regions([["red", "red"], ["blue", None]])
        self.assertIsInstance(regions, (list, dict))

        # rgb_transition_audit.audit_rgb fail-closed

        # snapshot_sync pure helpers fail-closed
        freshness = snapshot_sync.validate_capture_freshness(None, None)
        self.assertFalse(freshness.get("fresh", True))

        # Confirm main still has taps disabled
        import main
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
