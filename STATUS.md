# Slime AI — Offline Milestone Status

Last updated: 2026-12-08 (reliability-offline-hardening-2026-11; directory-rejection and extended safety invariants)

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
- `docs/OFFLINE_VALIDATION.md` documents offline test/diagnostic commands
- Latest verified local baseline (2026-12-08): **1345 tests ran, 0 failures, 17 skipped** (python -m unittest discover)
- Added synthetic fail-closed regression for screenshot_ingestor.extract_board rejecting directory paths (FileNotFoundError/IsADirectoryError; tempfile only; no private fixtures)
- Added synthetic AST-based safety regression for diagnostic scripts (check_grid, palette_calibration, region_detector, validate_vision, visualize_board, master) confirming they do not assign True to tap-enabling flags (no execution, no private fixtures)
- Added synthetic fail-closed regressions for extract_board rejecting invalid grid_size (non-list, wrong length, non-positive, bool, float) and invalid bounds (wrong length, non-finite, unordered, out-of-range) (tempfile only; no private fixtures)
- Extended synthetic safety-invariants regression to confirm command_dispatcher.TAP_ENABLED and controller.tap_enabled remain False
- Added synthetic fail-closed regressions for screenshot_ingestor.extract_board covering truncated PNG headers (UnidentifiedImageError) and calibration bounds that exceed image dimensions (ValueError before full analysis; tempfile only; no private fixtures)

- Extended synthetic safety-flags regression to additional advisory modules (colour_mapping_auditor, conveyor_consistency_auditor, conveyor_identity_matcher, conveyor_timeline, firing_observation, occupancy_mask, screenshot_diff, shooter_detector, shooter_order_planner, vision_validator) confirming taps remain disabled (in-memory only)
- Extended synthetic safety-flags regression to pure advisory planners and auditors (resource_manager, stable_core_auditor, storage_rule_audit, reachability_confidence, powerups, planner, capacity_aware_evolving_planner, evolving_board_planner, multi_batch_planner, multi_batch_candidate_planner) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
- Extended synthetic safety-flags regression to core engine and solver modules (execution_engine, solver, game_state, persistent_transition, snapshot_sync, readiness_coordinator) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
- Extended synthetic safety-flags regression to remaining advisory, utility, and vision modules (accessibility_auditor, accessibility_utils, calibrate_shooter_panel, capture_provenance, dynamic_multi_batch, firing_adapter, geometry_adapter, learner, rgb_transition_audit, sequential_firing_simulator, screenshot_observation_loader, shooter_loader, vision) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
- Extended synthetic safety-flags regression to geometry, lane, observation audit, and level loader modules (conveyor_geometry, level_loader, observation_region_audit, region_lane_mapper) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
- Added synthetic safety-invariants regression for command_dispatcher confirming TAP_ENABLED remains false, non-string commands raise TypeError, and TAP/empty/unknown are rejected (in-memory only; no private fixtures or live commands)

- Extended synthetic safety-flags regression to pure advisory/simulation modules (ammo_reconciliation, board_transition_auditor, bonded_group_simulator, color_components, color_matcher, decision_planner, dynamic_board_simulator, edge_change_guard, edge_confidence, firing_evaluator) confirming taps remain disabled (in-memory only; no private fixtures)
- Added synthetic full advisory chain regression covering board -> region_graph -> color_topology -> reachability.trace_lane (in-memory only; asserts safety flags remain disabled)

- Restored colour_mapping_auditor tests and added synthetic fail-closed regressions for audit_files (non-path inputs, non-object JSON, valid synthetic write preserving safety flags; tempfile only)

  - Hardened `observation_region_audit.audit_file` with TypeError on non-path input_path/output_path inputs and ValueError on non-object source JSON before filesystem write; synthetic regression added (tempfile only; no private fixtures)
- Extended synthetic safety-flags regression to geometry, observation, and capture modules (geometry_validation, identity_tracker, observation_pipeline, capture_pipeline, board_loader) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
  - Extended synthetic safety-flags regression to cover further report-producing modules (region_graph, color_topology, annotation_validator, screenshot_ingestor, controller) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
- Hardened `region_graph.audit_file` with TypeError on non-path source_path/output_path inputs and ValueError on non-object source JSON before filesystem access; synthetic regression added (tempfile only)
  - Added synthetic safety-flags regression confirming core modules keep taps disabled and do not claim gameplay verification (in-memory only; no private fixtures)
  - Hardened `readiness_coordinator.main` with TypeError on non-path observation_path/shooter_path inputs before any load_level call or filesystem access; synthetic regression added (no private fixtures)
  - Hardened `conveyor_identity_matcher.read` with TypeError on non-string name before any Path construction or filesystem access; synthetic regression added (no private fixtures)
  - Hardened `readiness_coordinator.read_json` with TypeError on non-string name before any Path construction or filesystem access; synthetic regression added (no private fixtures)
  - Added synthetic fail-closed regressions for `level_loader.load_level` (non-path observation/shooter paths and invalid level raise before any filesystem access; no private fixtures or taps)
  - Added synthetic safety-invariants regression confirming planning_gate and powerup_planner never enable taps or claim gameplay verification (in-memory only; no private fixtures)
  - Hardened `shooter_detector.verify_panel_crop`, `extract_panel_crop`, and `load_user_confirmed_bonded_groups` with TypeError on non-path inputs before Image.open or Path construction; synthetic regression added (tempfile only)
  - Hardened `controller.SlimeController.__init__` with TypeError on non-path data_dir before Path construction; synthetic regression added (tempfile only)
  - Hardened `orchestration.read_report` and `resolve_candidate_report_path` with TypeError on non-path inputs before any Path() construction or filesystem access; synthetic regression added (tempfile only, no private fixtures)
  - Hardened `evidence_coordinator.coordinate` with TypeError on non-path image_path/baseline_path inputs before filesystem access; synthetic regression added (no private fixtures)
  - Hardened `region_lane_mapper.audit_files` with TypeError on non-path calibration/observations/board inputs and ValueError on non-object JSON before filesystem access; synthetic regressions added (tempfile only)
  - Hardened `color_topology.audit_file` with TypeError on non-path source/output inputs and ValueError on non-object source JSON before filesystem or analysis work; synthetic regressions added (tempfile only)
  - Hardened `stable_core_auditor.sha256` with TypeError on non-path inputs before filesystem access; synthetic regression added (tempfile-based, no private screenshots)
  - Hardened `conveyor_consistency_auditor.load_json` with TypeError on non-path inputs before filesystem access; synthetic regression added
  - Moved calibration TypeError check in `screenshot_ingestor.extract_board` before filesystem access; synthetic regression added
  - Added TypeError fail-closed checks on `observation_pipeline.load_observation` (path/calibration) and `conveyor_geometry.audit_saved_calibration` (path) before filesystem access, plus synthetic regressions
  - Prior: main.run_diagnostics type/value checks; screenshot_diff / median_rgb / board_geometry hardenings; extensive synthetic advisory-chain regressions across planning, orchestration, conveyor, powerups, reachability, colour, and evidence modules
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
