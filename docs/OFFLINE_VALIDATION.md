# OFFLINE_VALIDATION.md

Branch: reliability-offline-hardening-2026-11

## Current baseline (2027-01-02, after hardening conveyor_identity_matcher report wrappers to fail closed)

- Full unit suite: 3726 tests collected, 0 failures attributable to this change, 17 skipped. One sandbox-specific I/O failure in storage_rule_audit report write (Errno 5) observed; previously noted as environment-specific and not caused by this change.
- GAME_TAPS_ENABLED remains False across all modules.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.
- All advisory and diagnostic paths keep GAME_TAPS_ENABLED = False, gameplay_verified = False, and live_execution_allowed = False.
- Synthetic edge-case regressions cover fail-closed TypeError/ValueError behaviour across dozens of modules.
- Non-breaking `*_report` wrappers provide structured ok/result/error + safety flags for key offline entry points (including the new conveyor_identity_matcher report fail-closed paths and additional edges, prior geometry-adapter report edges, prior conveyor-geometry report edges, prior color-topology report edges, prior conveyor-timeline report edges, and prior occupancy-mask edges, plus prior conveyor_timeline.build_timeline_report_report, screenshot_ingestor.classify_rgb_report and median_rgb_report, execution_engine.run_multi_batch_schedule_report, additional coverage for GameState.height_report / width_report, planner.evaluate_group_report, colour_mapping_auditor.distance_report, evidence_coordinator.is_edge_report, plus prior prepare_groups_report / score_result_report, snapshot_sync.validate_capture_freshness_report, evolving_board_planner.source_state_fingerprint_report, planner.available_groups_report, shooter_detector panel/scale/color reports, screenshot_diff.board_geometry_report / cell_sample_report / colour_difference_report, color_matcher.rgb_distance_report, reachability_auditor.trace_lane_report, GameState.height_report / width_report, ConveyorSimulator method reports, PowerUpInventory reports, ResourceManager.pause_report / resume_report / stop_report / can_process_report / status_report, GameState.transfer_from_storage_report / select_group_report, LifeState.available_report / seconds_until_next_report / update_report, GameState capacity and bonded-group reports, can_select_group_report, can_return_from_storage_report, can_add_to_conveyor_report, pixel_at_report, firing_evaluator.trace_firing_path_report, reachability_confidence.observation_confidence_report, annotate_report_report, sequential_firing_simulator validate_*_report, powerup_planner.score_powerup_candidates_report, and earlier wrappers) without altering existing contracts.

## Scope

Offline structural integrity, fail-closed input validation, and advisory simulation only.  
Does not establish live-game colour accuracy, conveyor mechanics, shooter identity, or Android/Termux readiness.

## Blockers

- Private evidence fixtures for Level 39 and conveyor observations.
- Human-reviewed labels for shooter identity, colour, ammunition, and bonded groups.
- Device-side screenshots, timings, and failure modes.
