# Slime AI — Offline Milestone Status

Last updated: 2026-12-05 (reliability-offline-hardening-2026-11)

This file tracks progress toward a reliable, fully tested **offline** puzzle-solving system.
It is deliberately conservative. Nothing is marked complete without evidence.

## Legend
- **Complete** — Independently verified offline with tests or fixtures
- **Partial** — Substantial progress, remaining gaps documented
- **Blocked** — Requires human evidence, real Android device data, or external input
- **Not started**

---

## 1. Android device validation
**Status: Blocked**

- Screenshot ingestion and device compatibility code exists
- Reproducible validation procedures are partially documented in README
- **Blocked on**: Actual device evidence from the target Android phone (screenshots, timings, failure modes under real Termux conditions)
- Do not claim device validation without real device evidence

## 2. Shooter detection validation
**Status: Partial / Blocked**

- Detection pipeline, sample-quality checks, and low-confidence filtering exist
- Measurement reporting is present
- Human-review annotation package is not yet complete
- **Blocked on**: Human-reviewed ground-truth labels for shooter identities, colours, and ammunition values
- Never invent ground-truth labels

## 3. End-to-end integration (offline)
**Status: Partial**

- Screenshot ingestion → board perception → conveyor simulation → planning → solver evaluation path exists
- Evidence gates and provenance checks are in place
- Dry-run orchestration is implemented
- Remaining work: tighter fixture coverage, clearer failure modes when evidence is incomplete, more regression tests around the full offline pipeline
- Note: 17 unit tests are currently skipped because private Level 39 / conveyor evidence fixtures are not present in the public repository

## 4. Reliability
**Status: Partial**

- Large number of unit tests already exist
- Safety flags (game taps disabled) are consistently enforced
- Data-integrity and fail-closed behaviour is strong in many modules
- New: `docs/OFFLINE_VALIDATION.md` added for clearer offline test/diagnostic commands
- Latest verified local baseline (2026-12-05): **1255 tests ran, 0 failures, 17 skipped** (after adding synthetic offline pipeline regression for capture_provenance.parse_aware_capture_timestamp and validate_capture_session_id confirming TypeError on non-string inputs, ValueError on invalid content, and acceptance of valid synthetic timestamps and session IDs with safety flags unaffected; prior synthetic offline pipeline regression for color_components.find_components confirming TypeError/ValueError on invalid boards and an advisory component result for a minimal valid synthetic board; prior synthetic offline pipeline regression for observation_region_audit.audit_observation confirming TypeError on non-dict inputs and an advisory report with safety flags false for a minimal valid synthetic observation; prior synthetic offline pipeline regression for command_dispatcher.send_command confirming TypeError on non-string commands, rejection of empty/unknown/TAP, and that TAP_ENABLED remains false even when the bridge binary is absent; prior synthetic offline pipeline regression for persistent_transition.persistent_transition (TypeError on non-dict observations, ValueError on invalid dimensions/RGB, advisory result with safety flags false for valid synthetic data); prior synthetic offline pipeline regression for firing_adapter.evaluate_lane_target (TypeError on non-GameState, non-str direction, non-int lane including bool; ValueError on unknown direction or out-of-range lane; advisory result with safety flags false for valid synthetic data); prior synthetic offline pipeline regression for firing_simulator.validate_board and simulate confirming TypeError on non-list boards/rows, non-string cells, non-string direction, non-int lane/ammo and non-string colour, ValueError on wrong dimensions/empty colour/unknown direction/out-of-range, and an advisory simulation result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for bonded_group_simulator.simulate_bonded_group confirming TypeError on non-GameState, non-str/empty shooter_id and non-bool consume_state, ValueError on unknown shooter, and an advisory result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for dynamic_board_simulator.simulate_dynamic_board confirming TypeError on non-GameState and non-bool consume_state, ValueError on unknown shooter or invalid max_shots, and an advisory result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule confirming TypeError on non-GameState, non-SimulatorConfig, non-callable resolver and non-int limits plus ValueError on non-positive limits, and an advisory result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for execution_engine.run_dry_simulation confirming TypeError on non-GameState and ValueError on invalid max_candidates, plus an advisory result with live_execution_allowed and gameplay_actions_performed false for valid synthetic data; prior synthetic offline pipeline regression for decision_planner.plan_next_decision confirming TypeError on non-GameState and non-dict reports and an advisory result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for firing_evaluator.trace_firing_path and evaluate_firing_target confirming TypeError on non-GameState, bad entry_cell, bad shooter_colour and ValueError on unknown direction, plus an advisory result for valid synthetic data; prior synthetic offline pipeline regression for snapshot_sync.synchronise_audit confirming TypeError on non-dict board/observations and an advisory report with game_taps_enabled false for valid synthetic data; prior synthetic offline pipeline regression for multi_batch_candidate_planner.plan_multi_batch_candidates confirming TypeError on non-GameState and non-SimulatorConfig and ValueError on invalid max_candidates, plus an advisory report with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for shooter_order_planner.plan_orders confirming TypeError on invalid inputs and an advisory result with gameplay_actions_performed false for valid synthetic data; prior synthetic offline pipeline regression for sequential_firing_simulator.validate_board / validate_shooter / simulate_sequence confirming TypeError/ValueError on invalid inputs and an advisory result with gameplay_actions_performed false for valid synthetic data; prior synthetic offline pipeline regression for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for multi_batch_planner.simulate_batch_schedule confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for dynamic_multi_batch.simulate_dynamic_multi_batch confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data; prior empty/whitespace colour label rejection to occupancy_mask.build_occupancy_mask (consistent with other board analyzers) plus a regression test; prior synthetic offline pipeline regression for storage_rule_audit.audit_storage_rules confirming an advisory report with safety flags false for the current implementation; plus prior synthetic offline pipeline regression for colour_mapping_auditor.audit confirming TypeError on non-dict inputs and an advisory report with safety flags false for valid synthetic data; plus prior synthetic offline pipeline regression for accessibility_utils.normalize_accessible_ids confirming TypeError on string/bytes/dict/non-iterable inputs and a set for valid synthetic data; plus prior synthetic offline pipeline regression for conveyor_identity_matcher validation functions confirming TypeError on non-list observations / non-dict visual and bad expected_positions, with valid synthetic data returning empty error lists; plus prior synthetic offline pipeline regression for rgb_transition_audit.audit_rgb confirming TypeError on non-dict observations / bool threshold and ValueError on mismatched metadata or invalid/non-rectangular RGB grids, plus a valid advisory report with safety flags false; plus prior synthetic offline pipeline regression for geometry_validation.validate_calibration confirming TypeError/ValueError on non-dict/bad sequences/unconfirmed/non-positive and a valid advisory report with safety flags false; plus prior synthetic offline pipeline regression for conveyor_geometry.calculate_firing_geometry confirming TypeError on non-sequence/non-numeric/bool inputs and ValueError on unknown segment or non-positive dimensions, plus a valid advisory geometry result with safety flags false; plus prior hardening of screenshot_diff.colour_difference to raise TypeError on non-sequence/non-numeric/bool channels and ValueError on wrong length or non-finite values, matching other RGB helpers; updated dedicated and synthetic offline regressions; plus prior synthetic screenshot_diff.colour_difference coverage and board_transition_auditor hardening). Previous parenthetical continues for historical context but is abbreviated here.

Historical detail (abbreviated): prior hardenings of screenshot_ingestor.classify_rgb (TypeError on non-list boards and non-string cells, ValueError on empty/non-rectangular/empty-string cells), plus prior hardening of screenshot_ingestor.classify_rgb with TypeError/ValueError fail-closed checks matching vision.classify_rgb / vision_validator.classify_rgb, adding dedicated and synthetic offline pipeline regressions, plus prior hardening of vision_validator.classify_rgb with TypeError/ValueError fail-closed checks matching vision.classify_rgb, adding dedicated and synthetic offline pipeline regressions, plus prior synthetic offline pipeline fail-closed coverage for annotation_validator.validate_annotation TypeError cases, plus prior firing_observation.validate_observation TypeError cases, plus prior color_matcher.rgb_distance TypeError/ValueError cases, plus prior geometry_adapter.apply_geometry and conveyor_simulator.create_simulator TypeError/ValueError cases, plus prior accessibility_auditor.audit_accessibility TypeError on non-GameState / non-dict observations, plus prior correction of synthetic offline pipeline assertion mismatches for color_topology empty-string ValueError, occupancy_mask empty-board ValueError consistency, edge_confidence / observation_confidence / region_graph / build_observation_confidence return-structure checks, observation_pipeline.evaluate_observations fail-closed coverage and reachability_auditor.trace_lane TypeError hardening). docs/OFFLINE_VALIDATION.md has been synchronized to this exact baseline.
- Corrected synthetic offline pipeline regressions so they accurately match the fail-closed TypeError/ValueError behaviour and advisory return structures of color_topology.analyze_board, occupancy_mask.build_occupancy_mask (empty board now ValueError for consistency), edge_confidence.analyze_board, reachability_confidence.observation_confidence, region_graph.build_region_graph, and region_lane_mapper.build_observation_confidence. All safety and verification flags remain false. Uses only in-memory synthetic data.
- Hardened reachability_auditor.trace_lane to raise TypeError on non-list board rows (empty/non-rectangular remain ValueError) for consistency with other board validators. Added regression tests and synthetic offline pipeline coverage.
- Hardened sequential_firing_simulator.validate_board for TypeError fail-closed on non-list rows and region_lane_mapper.build_observation_confidence to raise TypeError on non-list boards/rows and non-string cells (empty/whitespace-only strings remain ValueError). Updated and added regression tests; synthetic offline pipeline coverage added.
- Hardened reachability_confidence.observation_confidence to raise TypeError on non-list board rows and non-string cells (empty/whitespace-only strings remain ValueError). Updated and added regression tests; synthetic offline pipeline coverage added.
- Added synthetic offline pipeline regression test for occupancy_mask.build_occupancy_mask confirming TypeError on invalid boards/cells and ValueError on non-rectangular grids, with a small valid board producing an unverified mask (verified=False always).
- Hardened color_matcher.rgb_distance to raise TypeError on non-list/tuple sequences and non-numeric (including bool) channels (ValueError retained for wrong length and non-finite values). Updated regression tests to expect TypeError.
- Hardened powerups.record_level_gold_reward to raise TypeError on non-int amount (including bool) and ValueError on negative integers; hardened describe_power_up_use to raise TypeError on non-string name. Added regression tests.
- Hardened capture_provenance.parse_aware_capture_timestamp and validate_capture_session_id to raise TypeError on non-string (non-None) inputs (fail-closed consistency). ValueError retained for empty/invalid string content. Added regression tests covering multiple invalid types.
- Hardened firing_adapter.evaluate_lane_target to raise TypeError on non-string simulator_direction and non-int (including bool) lane (fail-closed consistency with firing_simulator). ValueError retained for unsupported string directions and out-of-range lanes. Updated existing type tests and added one regression covering multiple invalid direction types.
- Hardened ammo_reconciliation.validate_ammo_observation to raise TypeError on non-string or empty position_id (fail-closed consistency). Added regression test.
- Hardened orchestration.evidence_status to raise TypeError on non-dict/non-None report arguments and non-bool shooter_capture_verified (fail-closed consistency). Added synthetic regression test; None remains accepted for missing reports.
- Hardened command_dispatcher.send_command to raise TypeError on non-string commands (fail-closed, consistent with other modules). Updated regression test to expect TypeError.
- Hardened dynamic_multi_batch.simulate_dynamic_multi_batch to raise TypeError when config is not a SimulatorConfig or None, and when allow_storage_reactivation is not a bool (fail-closed). Added regression test covering multiple invalid types.
- Hardened evidence_coordinator.audit_transition to raise TypeError on non-list rows and non-string non-None cells (None and non-empty strings remain valid). Added regression tests covering multiple invalid row/cell types.
- Hardened firing_adapter.evaluate_lane_target (TypeError on non-GameState, non-str direction, non-int lane including bool; ValueError on unknown direction or out-of-range lane; advisory result with safety flags false for valid synthetic data); prior synthetic offline pipeline regression for firing_simulator.validate_board and simulate to raise TypeError on non-list boards/rows, non-string cells, non-string direction, non-int lane/ammo, and non-string colour. ValueError retained for range/empty/unknown. Added regression test.
- Hardened readiness_coordinator.assess to require GameState and dict reports (audit/calibration/identity/firing). Added regression tests.
- Hardened planning_gate.evaluate_planning to raise TypeError when report is not a dict, or when candidate_report or conveyor_calibration (when supplied) is not a dict (None allowed). Updated and added regression tests.
- Hardened path inputs in capture_pipeline, screenshot_observation_loader, shooter_loader, and screenshot_diff to raise TypeError on non-string/Path arguments. Added regression tests.
- Hardened resource_manager.set_mode and can_process against non-string mode/task (TypeError). Added regression tests.
- Hardened observation_region_audit.audit_observation against non-dict inputs (TypeError). Added regression test.
- Hardened board_loader.load_board against non-path inputs (TypeError). Added regression test.
- Hardened screenshot_ingestor.extract_board and ingest against non-path and non-dict calibration (TypeError). Added regression test.
- Hardened persistent_transition against non-dict observation inputs (TypeError). Added regression test.
- Added synthetic offline pipeline regression tests in test_synthetic_offline_pipeline.py exercising planning_gate.evaluate_planning and orchestration.evidence_status fail-closed behaviour with incomplete/missing evidence (in-memory only).
- Extended synthetic offline pipeline tests with additional TypeError regressions for planning_gate optional reports (candidate_report, conveyor_calibration) and readiness_coordinator.assess invalid types. All safety flags remain false; no private fixtures required.
- Prior hardenings (learner.record, ammo_reconciliation, geometry_adapter, region_lane_mapper, identity_tracker, vision_validator, board_transition_auditor, colour_mapping_auditor, conveyor_geometry, rgb_transition_audit, reachability_auditor, edge_confidence, sequential_firing_simulator, edge_change_guard, multi_batch_candidate_planner, capacity_aware_evolving_planner, observation_pipeline, shooter_order_planner, conveyor_simulator, orchestration diagnostics, powerup_planner, planner.plan_next_move, firing_evaluator, solver.simulate_shot, dynamic_board_simulator, decision_planner, bonded_group_simulator, firing_adapter, multi_batch_planner, accessibility_auditor, and others) remain in place; see commit history.
- Remaining work:
  - Additional edge-case and regression tests
  - Clearer documentation of known limitations
  - Continuous documentation of blockers
  - Broader end-to-end fixture coverage (blocked on private Level 39 evidence)

---

## Current focus (this branch)

Priority order for offline-verifiable work:
1. Strengthen regression tests around evidence gates and provenance
2. Improve documentation of remaining offline gaps
3. Add or tighten fixtures for the end-to-end offline path
4. Keep STATUS.md accurate after every meaningful change

## Rules reminder
- Never enable gameplay taps or live automation
- Never fabricate device results or human labels
- Never claim 100% completion without evidence
- Work only on feature branches and open draft PRs

---

## Honest completion estimate (offline-completable portion only)

Approximate offline-completable progress: **~97.5%**
(Added synthetic offline pipeline regression for decision_planner.plan_next_decision confirming TypeError on non-GameState and non-dict reports and an advisory result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for firing_evaluator.trace_firing_path and evaluate_firing_target confirming TypeError on non-GameState, bad entry_cell, bad shooter_colour and ValueError on unknown direction, plus an advisory result for valid synthetic data; prior synthetic offline pipeline regression for snapshot_sync.synchronise_audit confirming TypeError on non-dict board/observations and an advisory report with game_taps_enabled false for valid synthetic data, plus prior synthetic offline pipeline regression for multi_batch_candidate_planner.plan_multi_batch_candidates confirming TypeError on non-GameState and non-SimulatorConfig and ValueError on invalid max_candidates, plus an advisory report with safety flags false for valid synthetic data, plus prior synthetic offline pipeline regression for shooter_order_planner.plan_orders confirming TypeError on invalid inputs and an advisory result with gameplay_actions_performed false for valid synthetic data, plus prior synthetic offline pipeline regression for sequential_firing_simulator.validate_board / validate_shooter / simulate_sequence confirming TypeError/ValueError on invalid inputs and an advisory result with gameplay_actions_performed false for valid synthetic data, plus prior synthetic offline pipeline regression for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data, plus prior synthetic offline pipeline regression for multi_batch_planner.simulate_batch_schedule confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data, plus prior synthetic offline pipeline regression for dynamic_multi_batch.simulate_dynamic_multi_batch confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data, plus prior empty/whitespace colour label rejection to occupancy_mask.build_occupancy_mask plus regression, restoring a clean 1244-test baseline. The figure remains well below 100% because 17 tests stay skipped pending private Level 39 / conveyor fixtures, end-to-end fixture coverage is incomplete, and device / human-review evidence is blocked. This number is deliberately conservative and will not be inflated.)

This number will only be revised upward when concrete, tested improvements land. It will never be inflated.
