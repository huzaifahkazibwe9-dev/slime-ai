# Offline Validation Guide

This document describes the supported offline validation path for Slime AI.
It does **not** claim device validation or gameplay verification.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt` (`Pillow`, `numpy`)
- No live game interaction is performed by any command below

## Quick offline checks

```bash
# Syntax check of deployment scripts
bash -n build_pipeline.sh deploy_termux.sh

# Compile all Python modules
python -m compileall -q .

# Run the full unit test suite
python -m unittest discover -v
```

## Current verified baseline

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-08):
- Added synthetic fail-closed regression for screenshot_ingestor.extract_board rejecting directory paths (FileNotFoundError/IsADirectoryError; tempfile only; no private fixtures)
- Added synthetic AST-based safety regression for diagnostic scripts confirming no True assignments to tap flags (no execution or private fixtures)
- Extended synthetic safety-invariants regression to confirm command_dispatcher.TAP_ENABLED and controller.tap_enabled remain False
**1345 tests ran, 0 failures, 17 skipped**

Recent offline-verifiable changes on this branch:
- Added synthetic fail-closed regressions for screenshot_ingestor.extract_board (truncated PNG header raises UnidentifiedImageError; out-of-bounds calibration raises ValueError; tempfile only; no private fixtures)

- Extended synthetic safety-flags regression to additional advisory modules confirming taps remain disabled (in-memory only; no private fixtures)
- Extended synthetic safety-flags regression to pure advisory planners and auditors (resource_manager, stable_core_auditor, storage_rule_audit, reachability_confidence, powerups, planner, capacity_aware_evolving_planner, evolving_board_planner, multi_batch_planner, multi_batch_candidate_planner) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
- Extended synthetic safety-flags regression to core engine and solver modules (execution_engine, solver, game_state, persistent_transition, snapshot_sync, readiness_coordinator) confirming taps remain disabled (in-memory only; no private fixtures)
- Extended synthetic safety-flags regression to remaining advisory, utility, and vision modules (accessibility_auditor, accessibility_utils, calibrate_shooter_panel, capture_provenance, dynamic_multi_batch, firing_adapter, geometry_adapter, learner, rgb_transition_audit, sequential_firing_simulator, screenshot_observation_loader, shooter_loader, vision) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
- Extended synthetic safety-flags regression to geometry, lane, observation audit, and level loader modules (conveyor_geometry, level_loader, observation_region_audit, region_lane_mapper) confirming taps remain disabled and no gameplay verification is claimed (in-memory only; no private fixtures)
- Added synthetic safety-invariants regression for command_dispatcher confirming TAP_ENABLED remains false, non-string commands raise TypeError, and TAP/empty/unknown are rejected (in-memory only; no private fixtures or live commands)

- Extended synthetic safety-flags regression to pure advisory/simulation modules (ammo_reconciliation, board_transition_auditor, bonded_group_simulator, color_components, color_matcher, decision_planner, dynamic_board_simulator, edge_change_guard, edge_confidence, firing_evaluator) confirming taps remain disabled (in-memory only; no private fixtures)
- Added synthetic full advisory chain regression from board through region graph, colour topology and reachability lane (in-memory only; no private fixtures; safety flags confirmed disabled)

- Restored colour_mapping_auditor tests and added synthetic fail-closed regressions for audit_files (non-path inputs, non-object JSON, valid synthetic write preserving safety flags; tempfile only)

- Hardened `observation_region_audit.audit_file` with TypeError on non-path input_path/output_path and ValueError on non-object JSON before filesystem write; synthetic regression added (tempfile only)
- Extended synthetic safety-flags regression to geometry, observation, and capture modules (geometry_validation, identity_tracker, observation_pipeline, capture_pipeline, board_loader) confirming taps remain disabled (in-memory only)
- Extended synthetic safety-flags regression to further report-producing modules (region_graph, color_topology, annotation_validator, screenshot_ingestor, controller) confirming taps remain disabled (in-memory only)
- Hardened `region_graph.audit_file` with TypeError checks on non-path source_path/output_path inputs and ValueError on non-object source JSON before filesystem access; synthetic regression added (tempfile only)
- Added synthetic safety-flags regression confirming core modules keep taps disabled and do not claim gameplay verification (in-memory only; no private fixtures)
- Hardened `readiness_coordinator.main` with TypeError checks on non-path observation_path/shooter_path before any load_level or filesystem access; synthetic regression added (no private fixtures)
- Hardened `conveyor_identity_matcher.read` with TypeError check on non-string name before any Path construction or filesystem access; synthetic regression added (no private fixtures)
- Hardened `readiness_coordinator.read_json` with TypeError check on non-string name before any Path construction or filesystem access; synthetic regression added (no private fixtures)
- Added synthetic fail-closed regressions for `level_loader.load_level` (non-path observation/shooter paths and invalid level raise before any filesystem access; no private fixtures or taps)
- Added synthetic safety-invariants regression confirming planning_gate and powerup_planner never enable taps or claim gameplay verification (in-memory only)
- Hardened `shooter_detector.verify_panel_crop`, `extract_panel_crop`, and `load_user_confirmed_bonded_groups` with TypeError checks on non-path inputs before Image.open or Path construction; synthetic regression added (tempfile only)

- Hardened `controller.SlimeController.__init__` with TypeError checks on non-path data_dir before Path construction; synthetic regression added (tempfile only)

- Hardened `orchestration.read_report` and `resolve_candidate_report_path` with TypeError checks on non-path inputs before any Path() construction or filesystem access; synthetic regression added (tempfile only)

- Hardened `evidence_coordinator.coordinate` with TypeError checks on non-path image_path/baseline_path inputs before filesystem access; synthetic regression added (no private fixtures)

- Hardened `region_lane_mapper.audit_files` with TypeError checks on non-path calibration_path/observations_path/board_path inputs and ValueError on non-object JSON before filesystem access; synthetic regressions added (tempfile only)

- Hardened `color_topology.audit_file` with TypeError checks on non-path source_path/output_path inputs and ValueError on non-object JSON before filesystem access or board analysis; synthetic regressions added (tempfile only)

- Hardened `stable_core_auditor.sha256` with TypeError checks on non-path inputs before filesystem access; synthetic regression added (tempfile only)

- Hardened `conveyor_consistency_auditor.load_json` with TypeError checks on non-path inputs before filesystem access; synthetic regression added

- Moved calibration TypeError check in `screenshot_ingestor.extract_board` before filesystem access; synthetic regression added

- Hardened `observation_pipeline.load_observation` with TypeError checks on path/calibration before filesystem access; synthetic regression added
- Hardened `conveyor_geometry.audit_saved_calibration` with TypeError on non-path inputs and ValueError on non-object JSON; synthetic regression added
- Prior: fail-closed hardenings across screenshot_diff, median_rgb, board_geometry, main.run_diagnostics, planning/orchestration evidence gates, and many advisory modules
- Extensive synthetic advisory-chain regressions in `test_synthetic_offline_pipeline.py` (in-memory only; no private fixtures or gameplay taps)

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not in the public repository.

## Safety invariants (always true offline)

- `GAME_TAPS_ENABLED` / `TAP_ENABLED` remain false
- No command path sends live game taps
- Incomplete or missing evidence fails closed (no planning authorization)
- Human-reviewed labels and device results are never fabricated

## What is still blocked

1. **Android device validation** — needs real device screenshots, timings, and Termux failure modes
2. **Shooter detection ground truth** — needs human-reviewed labels for identities, colours, and ammunition
3. **Private fixture tests** — 17 skipped tests need Level 39 / conveyor evidence packages

See `STATUS.md` for the milestone tracker.
