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

# Full unit suite (expected: 0 failures; some tests skipped without private fixtures)
python -m unittest discover
```

## Current verified baseline
- Latest: Extended synthetic offline end-to-end pipeline regressions for shooter_loader.load_shooters (advisory Shooter objects with accessible remaining False, no gameplay flags claimed; fail-closed TypeError/ValueError on non-path inputs and malformed detection payloads including non-list shooters, invalid IDs/colours, undersized bonded groups; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. Updates baseline to 1575 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for accessibility_utils.normalize_accessible_ids (advisory ID set with no gameplay flags claimed; fail-closed TypeError on string/bytes/dict/non-iterable observed; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Updates baseline to 1573 tests. No private fixtures. Offline/advisory only.

- Latest: Added synthetic safety confirmation regression (occupancy_mask and GameState keep taps disabled and occupancy provisional on pure in-memory data; fail-closed on malformed boards). Updates baseline to 1571 tests. No private fixtures. Offline/advisory only.
Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-15):
- Extended synthetic offline end-to-end pipeline regressions for firing_adapter.evaluate_lane_target (advisory result with no gameplay_actions_performed/game_taps_enabled/evidence_verified claimed, source inputs not mutated; fail-closed TypeError/ValueError on non-GameState, non-string direction, unsupported direction, non-int/bool lane, out-of-range lane, invalid shooter_colour; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for orchestration.run_multi_batch_diagnostic (advisory report with evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remaining false, source_state_unchanged True; fail-closed TypeError on non-GameState; invalid max_candidates captured as diagnostic error status; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for execution_engine.run_dry_simulation (advisory report with evidence_verified/live_execution_allowed/gameplay_actions_performed remaining false, source_state_unchanged True; fail-closed TypeError/ValueError on non-GameState, non-positive max_candidates, bool max_candidates; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior:
Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-14):
- Extended synthetic offline end-to-end pipeline regressions for controller.SlimeController (advisory status with tap_enabled, gameplay_ready, touch_injection and gameplay_actions_performed remaining false; fail-closed on non-string/empty/unknown commands and TAP; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for geometry_validation.validate_calibration (advisory report with actual_firing_verified and gameplay_access_enabled remaining false, all coordinate checks passed on synthetic calibration; fail-closed TypeError/ValueError on non-dict data, unconfirmed calibration, invalid sizes, bool/negative dimensions, non-list shooters, empty ids; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for powerups.describe_power_up_use / PowerUpInventory.purchase_plan (advisory results with purchase_performed and game_action_performed remaining false, no gameplay_verified claimed; fail-closed TypeError/ValueError on non-string name, negative/invalid gold/prices/charges; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for capture_provenance and command_dispatcher (advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for firing_observation.validate_observation (fail-closed TypeError on non-string/empty position_id, non-string direction, non-bool directly_observed, non-list/tuple cell, non-int ammo; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.


- Prior: Extended synthetic offline end-to-end pipeline regressions for screenshot_ingestor.classify_rgb / median_rgb / extract_board (fail-closed TypeError/ValueError on non-sequence RGB, wrong-length, bool/non-finite channels, non-image, non-int coordinates, out-of-bounds neighborhood, non-string path, non-dict calibration; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for storage_rule_audit.audit_storage_rules (advisory report with live_execution_enabled and gameplay_rule_verified remaining false, reactivation_policy UNVERIFIED_KEEP_DISABLED, fail-closed SystemExit on policy violation; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for color_components.find_components (fail-closed TypeError/ValueError on non-list board, non-list rows, non-rectangular board, non-string/empty colour labels; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified remains False/unclaimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for snapshot_sync.synchronise_audit / validate_capture_freshness (fail-closed TypeError/ValueError on non-dict board/observations, non-string timestamps, naive datetime; advisory chain to occupancy_mask on pure in-memory synthetic data confirming game_taps_enabled remains False, no gameplay_verified claimed, inputs not mutated, occupancy provisional, planning_allowed_by_sync only when synchronised). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for conveyor_geometry.calculate_firing_geometry (fail-closed TypeError/ValueError on non-string segment, non-pair coordinates/image_size/board_bounds/grid_size, bool components, unknown segment, non-positive dimensions; advisory chain to occupancy_mask on pure in-memory synthetic data confirming game_taps_enabled remains False, no actual_firing_verified/gameplay_access_enabled claimed, verified_screen_position False when not requested, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for persistent_transition.persistent_transition (fail-closed TypeError/ValueError on non-dict observations, invalid grid_size/image_size/bounds, missing/non-rectangular/invalid RGB grids, non-finite or negative thresholds, boolean/out-of-range RGB samples; advisory chain to occupancy_mask on pure in-memory synthetic data confirming tile_removals_verified/board_transition_verified/game_taps_enabled remain False, persistent_changes_are_candidates_only True, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for firing_evaluator.evaluate_firing_target / trace_firing_path (fail-closed TypeError/ValueError on non-GameState, non-pair entry_cell, bool coordinates, unsupported direction, invalid shooter_colour; advisory chain to occupancy_mask on pure in-memory synthetic data confirming no gameplay_actions_performed/game_taps_enabled/evidence_verified claimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for sequential_firing_simulator.simulate_sequence (fail-closed TypeError/ValueError on non-list board, non-list shooters, empty/non-rectangular board, non-dict shooters, bool lane/ammo, negative ammo, unsupported direction; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_actions_performed remains False, original_board_unchanged True, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for multi_batch_candidate_planner.plan_multi_batch_candidates (fail-closed TypeError/ValueError on non-GameState, non-positive max_candidates, non-SimulatorConfig config; advisory chain to occupancy_mask on pure in-memory synthetic data confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for multi_batch_planner.simulate_batch_schedule (fail-closed TypeError on non-list shooter_records/batches, non-dict items, non-int storage_occupied, non-bool allow_storage_reactivation, non-SimulatorConfig config; advisory chain to occupancy_mask on pure in-memory synthetic data confirming live_execution_allowed/gameplay_actions_performed/timing_calibrated_to_game remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for evolving_board_planner.plan_evolving_board (fail-closed TypeError/ValueError on non-GameState, non-int/non-positive max_nodes/beam_width, non-callable accessibility_resolver; advisory chain to occupancy_mask on pure in-memory synthetic data confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Fixed screenshot_diff.colour_difference non-finite ValueError and path TypeError messages that regressed after the Pillow getdata deprecation change. Added synthetic bonded_group_simulator advisory chain. Behaviour of cell_sample unchanged.
- Fixed Pillow deprecation: screenshot_diff.cell_sample now uses Image.get_flattened_data() (with getdata fallback) so the suite is free of DeprecationWarning under current Pillow and ready for Pillow 14.
- Extended synthetic offline end-to-end pipeline regressions for reachability_confidence.annotate_report (fail-closed TypeError/ValueError on non-dict report, non-list/empty/non-rectangular confidence matrix, dimension mismatch; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified/game_taps_enabled/confidence_verification_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

**1566 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## Safety

- `GAME_TAPS_ENABLED` remains False in all offline paths
- No module claims `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules
