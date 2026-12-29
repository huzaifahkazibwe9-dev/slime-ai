# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-29, after adding occupancy_mask.build_occupancy_mask_report with safety flags)

- Full unit suite: 2764 tests, 0 failures, 17 skipped.
- Latest additions: occupancy_mask.build_occupancy_mask_report returns dict with ok, result, and explicit game_taps_enabled: False, live_execution_allowed: False, gameplay_verified: False. Prior: firing_observation.validate_observation_report returns dict with ok, message, and explicit game_taps_enabled: False, live_execution_allowed: False, gameplay_verified: False. Prior: capture_provenance report wrappers (parse_aware_capture_timestamp_report, validate_capture_session_id_report, parse_exif_capture_time_report) return dicts with explicit game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False. Prior: conveyor_identity_matcher main() validation-failure and candidate-tracking reports now include canonical game_taps_enabled: False (alongside existing gameplay_taps_enabled). Prior: storage_rule_audit.audit_storage_rules now includes game_taps_enabled: False (alongside existing live_execution_allowed, gameplay_verified, and live_execution_enabled). Prior: geometry_adapter.apply_geometry now explicitly re-sets game_taps_enabled: False, gameplay_verified: False, and live_execution_allowed: False on the returned geometry dict (which already contained them from conveyor_geometry.calculate_firing_geometry). Prior: shooter_detector.identify_color now includes live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False. assess_color_sample now includes game_taps_enabled: False (alongside existing live_execution_allowed and gameplay_verified). Prior: conveyor_timeline.build_timeline_report and ConveyorSimulator.report now include game_taps_enabled: False and gameplay_verified: False (alongside existing live_execution_allowed: False). Prior: region_detector.find_connected_regions now includes game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False on every region dict. Prior: controller.status() return dict now includes game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False. Prior: capture_pipeline.load_capture_config() return dict now includes game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False. Prior: level_loader.load_level() audit dict now includes game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False. Prior: calibrate_shooter_panel.create_preview() return dict now includes game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False. Prior: vision.analyse() output, conveyor_identity_matcher main() reports (validation-failure and candidate-tracking paths), screenshot_diff.compare, snapshot_sync.validate_capture_freshness / synchronise_audit / synchronise_bundle, solver.ShotResult, resource_manager.status() and powerups.purchase_plan / describe_power_up_use, board_loader.load_board, conveyor_timeline, ConveyorSimulator.report, shooter_detector.assess_color_sample, restored complete screenshot_ingestor and screenshot_observation_loader, palette_calibration, observation_region_audit, reachability_confidence, firing_simulator, planning_gate, color_components, and many earlier modules. Pure in-memory / offline artefact staging only. GAME_TAPS_ENABLED remains False.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.
- All advisory and diagnostic paths keep GAME_TAPS_ENABLED = False, gameplay_verified = False, and live_execution_allowed = False.
- Synthetic edge-case regressions cover fail-closed TypeError/ValueError behaviour across dozens of modules.

## Scope

Offline structural integrity, fail-closed input validation, and advisory simulation only.  
Does not establish live-game colour accuracy, conveyor mechanics, shooter identity, or Android/Termux readiness.

## Blockers

- Private evidence fixtures for Level 39 and conveyor observations.
- Human-reviewed labels for shooter identity, colour, ammunition, and bonded groups.
- Device-side screenshots, timings, and failure modes.
