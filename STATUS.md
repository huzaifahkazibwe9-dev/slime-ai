Last updated: 2026-12-15 (reliability-offline-hardening-2026-11; added firing_adapter advisory chain; verified 1566-test baseline)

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

- Screenshot ingestion to board perception to conveyor simulation to planning to solver evaluation path exists
- Evidence gates and provenance checks are in place
- Dry-run orchestration is implemented
- Remaining work: tighter fixture coverage, clearer failure modes when evidence is incomplete, more regression tests around the full offline pipeline
- Note: 17 unit tests are currently skipped because private Level 39 / conveyor evidence fixtures are not present in the public repository

## 4. Reliability
- Latest: Extended synthetic offline end-to-end pipeline regressions for firing_adapter.evaluate_lane_target (advisory result with no gameplay_actions_performed/game_taps_enabled/evidence_verified claimed, source inputs not mutated; fail-closed TypeError/ValueError on non-GameState, non-string direction, unsupported direction, non-int/bool lane, out-of-range lane, invalid shooter_colour; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for orchestration.run_multi_batch_diagnostic (advisory report with evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remaining false, source_state_unchanged True; fail-closed TypeError on non-GameState; invalid max_candidates captured as diagnostic error status; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for execution_engine.run_dry_simulation (advisory report with evidence_verified/live_execution_allowed/gameplay_actions_performed remaining false, source_state_unchanged True; fail-closed TypeError/ValueError on non-GameState, non-positive max_candidates, bool max_candidates; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for controller.SlimeController (advisory status with tap_enabled, gameplay_ready, touch_injection and gameplay_actions_performed remaining false; fail-closed on non-string/empty/unknown commands and TAP; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for geometry_validation.validate_calibration (advisory report with actual_firing_verified and gameplay_access_enabled remaining false, all coordinate checks passed on synthetic calibration; fail-closed TypeError/ValueError on non-dict data, unconfirmed calibration, invalid sizes, bool/negative dimensions, non-list shooters, empty ids; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for powerups.describe_power_up_use / PowerUpInventory.purchase_plan (advisory results with purchase_performed and game_action_performed remaining false, no gameplay_verified claimed; fail-closed TypeError/ValueError on non-string name, negative/invalid gold/prices/charges; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled claimed). No private fixtures. Offline/advisory only.


- Prior: Extended synthetic offline end-to-end pipeline regressions for firing_observation.validate_observation (fail-closed TypeError on non-string/empty position_id, non-string direction, non-bool directly_observed, non-list/tuple cell, non-int ammo; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for screenshot_ingestor.classify_rgb / median_rgb / extract_board (fail-closed TypeError/ValueError on non-sequence RGB, wrong-length, bool/non-finite channels, non-image, non-int coordinates, out-of-bounds neighborhood, non-string path, non-dict calibration; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for storage_rule_audit.audit_storage_rules (advisory report with live_execution_enabled and gameplay_rule_verified remaining false, reactivation_policy UNVERIFIED_KEEP_DISABLED, fail-closed SystemExit on policy violation; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled claimed). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for color_components.find_components (fail-closed TypeError/ValueError on non-list board, non-list rows, non-rectangular board, non-string/empty colour labels; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified remains False/unclaimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for snapshot_sync.synchronise_audit / validate_capture_freshness (fail-closed TypeError/ValueError on non-dict board/observations, non-string timestamps, naive datetime; advisory chain to occupancy_mask on pure in-memory synthetic data confirming game_taps_enabled remains False, no gameplay_verified claimed, inputs not mutated, occupancy provisional, planning_allowed_by_sync only when synchronised). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for region_lane_mapper.map_lane_regions / build_observation_confidence (fail-closed TypeError/ValueError on non-list board, non-dict graph/reachability, invalid confidence, empty/non-rectangular board, mismatched region grid, non-string/empty colour labels; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified/game_taps_enabled/planning_authorized/shooter_identity_verified/colour_mapping_verified remain False, inputs not mutated, occupancy provisional, confidence labels provisional/requires_confirmation only). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for conveyor_geometry.calculate_firing_geometry (fail-closed TypeError/ValueError on non-string segment, non-pair coordinates/image_size/board_bounds/grid_size, bool components, unknown segment, non-positive dimensions; advisory chain to occupancy_mask on pure in-memory synthetic data confirming game_taps_enabled remains False, no actual_firing_verified/gameplay_access_enabled claimed, verified_screen_position False when not requested, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for persistent_transition.persistent_transition (fail-closed TypeError/ValueError on non-dict observations, invalid grid_size/image_size/bounds, missing/non-rectangular/invalid RGB grids, non-finite or negative thresholds, boolean/out-of-range RGB samples; advisory chain to occupancy_mask on pure in-memory synthetic data confirming tile_removals_verified/board_transition_verified/game_taps_enabled remain False, persistent_changes_are_candidates_only True, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for firing_evaluator.evaluate_firing_target / trace_firing_path (fail-closed TypeError/ValueError on non-GameState, non-pair entry_cell, bool coordinates, unsupported direction, invalid shooter_colour; advisory chain to occupancy_mask on pure in-memory synthetic data confirming no gameplay_actions_performed/game_taps_enabled/evidence_verified claimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for sequential_firing_simulator.simulate_sequence (fail-closed TypeError/ValueError on non-list board, non-list shooters, empty/non-rectangular board, non-dict shooters, bool lane/ammo, negative ammo, unsupported direction; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_actions_performed remains False, original_board_unchanged True, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for multi_batch_candidate_planner.plan_multi_batch_candidates (fail-closed TypeError/ValueError on non-GameState, non-positive max_candidates, non-SimulatorConfig config; advisory chain to occupancy_mask on pure in-memory synthetic data confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for multi_batch_planner.simulate_batch_schedule (fail-closed TypeError on non-list shooter_records/batches, non-dict items, non-int storage_occupied, non-bool allow_storage_reactivation, non-SimulatorConfig config; advisory chain to occupancy_mask on pure in-memory synthetic data confirming live_execution_allowed/gameplay_actions_performed/timing_calibrated_to_game remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for evolving_board_planner.plan_evolving_board (fail-closed TypeError/ValueError on non-GameState, non-int/non-positive max_nodes/beam_width, non-callable accessibility_resolver; advisory chain to occupancy_mask on pure in-memory synthetic data confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Fixed regressions in screenshot_diff.colour_difference (non-finite numbers now raise ValueError as expected by tests; path validation emits specific before_path/after_path messages) introduced while replacing getdata(). Added synthetic offline advisory-chain regression for bonded_group_simulator.simulate_bonded_group (fail-closed TypeError/ValueError on invalid GameState/shooter_id; chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified/evidence_verified/live_execution_allowed/game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.
- Prior: Replaced deprecated PIL.Image.getdata() with get_flattened_data() (fallback retained) in screenshot_diff.cell_sample to eliminate DeprecationWarning and prepare for Pillow 14 removal. Behaviour unchanged; cell_sample unit tests still pass. No private fixtures. Offline only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for planning_gate.evaluate_planning (fail-closed TypeError on non-dict report/candidate_report/conveyor_calibration; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified/game_taps_enabled/actions_performed remain False, planning_evidence_verified False on incomplete evidence, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for reachability_confidence.annotate_report (fail-closed TypeError/ValueError on non-dict report, non-list/empty/non-rectangular confidence matrix, dimension mismatch; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified/game_taps_enabled/confidence_verification_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for GameState construction (fail-closed TypeError on non-list board, non-dict shooters, non-Shooter values, non-list conveyor/storage; advisory chain to occupancy_mask on pure in-memory synthetic data confirming construction succeeds, no gameplay_verified/game_taps_enabled/actions_performed claimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for conveyor_identity_matcher.validate_visual_observations / validate_visual_provenance / validate_observation_provenance (fail-closed TypeError/ValueError on non-list observations, non-collection expected_positions, non-dict visual; advisory chain to occupancy_mask on pure in-memory synthetic data confirming errors empty only on valid data, identity_verified and gameplay_taps_enabled remain unclaimed/False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for conveyor_consistency_auditor.build_consistency_report (fail-closed TypeError/ValueError on non-dict timeline/original, invalid snapshots, empty/non-string position ids, non-dict observations; advisory chain to occupancy_mask on pure in-memory synthetic data confirming identity_verified and gameplay_taps_enabled remain False, overall_status candidate-only, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

## 5. Documentation
- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the verified test baseline
- Safety invariants (no gameplay taps, no fabricated device results) documented and enforced in tests

## Honest blockers (require human / device evidence)
1. Real Android device screenshots, timings, and failure modes under Termux
2. Human-reviewed ground-truth labels for shooters, colours, ammunition, bonded groups
3. Private Level 39 / conveyor fixtures for the 17 currently skipped evidence-gated tests
4. Live-game conveyor timing and tile-removal semantics (cannot be fully validated offline)
