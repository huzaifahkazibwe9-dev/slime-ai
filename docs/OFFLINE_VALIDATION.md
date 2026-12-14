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

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-14):
- Extended synthetic offline end-to-end pipeline regressions for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule (fail-closed TypeError/ValueError on non-GameState / invalid max_nodes / invalid board_plan; advisory chain to occupancy_mask on pure in-memory synthetic data confirming game_taps_enabled / evidence_verified / live_execution_allowed remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

Prior: Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-14):
- Extended synthetic offline end-to-end pipeline regressions for reachability_confidence.annotate_report (fail-closed TypeError/ValueError on non-dict report, non-list/empty/non-rectangular confidence matrix, dimension mismatch; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified/game_taps_enabled/confidence_verification_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for GameState construction (fail-closed TypeError on non-list board, non-dict shooters, non-Shooter values, non-list conveyor/storage; advisory chain to occupancy_mask on pure in-memory synthetic data confirming construction succeeds, no gameplay_verified/game_taps_enabled/actions_performed claimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for conveyor_identity_matcher.validate_visual_observations / validate_visual_provenance / validate_observation_provenance (fail-closed TypeError/ValueError on non-list observations, non-collection expected_positions, non-dict visual; advisory chain to occupancy_mask on pure in-memory synthetic data confirming errors empty only on valid data, identity_verified and gameplay_taps_enabled remain unclaimed/False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for conveyor_consistency_auditor.build_consistency_report (fail-closed TypeError/ValueError on non-dict timeline/original, invalid snapshots, empty/non-string position ids, non-dict observations; advisory chain to occupancy_mask on pure in-memory synthetic data confirming identity_verified and gameplay_taps_enabled remain False, overall_status candidate-only, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for colour_mapping_auditor.audit (fail-closed TypeError/ValueError on non-dict board_data/shooter_data/mapping_data, invalid board/raw_rgb structure, invalid RGB samples, invalid colour labels; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified, gameplay_taps_enabled and per-result verified remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for color_matcher.build_color_match_report (fail-closed TypeError/ValueError on non-dict board_data/shooter_data, empty/non-rectangular raw_rgb, invalid RGB samples, invalid threshold; advisory chain to occupancy_mask on pure in-memory synthetic data confirming confirmed_targets, gameplay_colour_mapping_verified and game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for color_topology.analyze_board (fail-closed TypeError/ValueError on non-list boards, empty boards, non-rectangular boards, non-string/empty/whitespace colour labels; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified, pixel_removal_verified and game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for planner.plan_next_move (fail-closed TypeError on non-GameState or non-dict reports; advisory chain to occupancy_mask on pure in-memory synthetic data confirming None result on incomplete evidence, no gameplay_verified or game_taps_enabled claimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for reachability_auditor.trace_lane (fail-closed TypeError/ValueError on non-list boards, empty boards, non-rectangular boards, non-string/bool cells, invalid first_cell/direction/target_colour; advisory chain to occupancy_mask on pure in-memory synthetic data confirming no gameplay_verified or game_taps_enabled claimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for evidence_coordinator.audit_transition (fail-closed TypeError/ValueError on non-list boards, empty boards, non-rectangular boards, non-string/bool cells; advisory chain to occupancy_mask on pure in-memory synthetic data confirming transition_verified, tile_removals_verified and game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

Prior: Extended synthetic offline end-to-end pipeline regressions for region_graph.build_region_graph (fail-closed TypeError/ValueError on non-list boards, empty boards, non-rectangular boards, non-string/empty/bool colour labels; advisory chain to occupancy_mask on pure in-memory synthetic data confirming gameplay_verified and game_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

Prior: Extended synthetic offline end-to-end pipeline regressions for rgb_transition_audit.audit_rgb (fail-closed TypeError/ValueError on non-dict observations, invalid threshold, non-list/non-rectangular RGB grids, invalid RGB samples; advisory chain to occupancy_mask on pure in-memory synthetic data confirming visual_transition_verified and tile_removals_verified remain False, game_taps_enabled False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

Prior: Extended synthetic offline end-to-end pipeline regressions for identity_tracker.validate_observations (fail-closed TypeError/ValueError on non-list observations or non-dict shooters/positions; advisory chain to occupancy_mask on pure in-memory synthetic data confirming errors empty only with explicit verified=True, inputs not mutated, occupancy provisional, all safety flags false). No private fixtures. Offline/advisory only.

Prior: Extended synthetic offline end-to-end pipeline regressions for edge_change_guard.inspect_edge_changes (fail-closed TypeError/ValueError on non-list boards, empty boards, non-rectangular boards, invalid cell types/values; advisory chain to occupancy_mask on pure in-memory synthetic boards confirming board_transition_verified and game_taps_enabled remain False, gameplay_verified not claimed, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions for ammo_reconciliation.validate_ammo_observation / reconcile_simulated_ammo (fail-closed TypeError on invalid position_id/observations; advisory chain to occupancy_mask on pure in-memory synthetic data confirming verified only with explicit confirmation, reconciliation status advisory, inputs not mutated, occupancy provisional, all safety flags false). No private fixtures. Offline/advisory only.
- Prior advisory chains on this branch include annotation_validator, planning_gate, colour_mapping_auditor, vision_validator, resource_manager, accessibility_auditor, board_transition_auditor, edge_confidence, geometry_adapter, decision_planner, observation_pipeline, readiness_coordinator, solver, and related modules (in-memory only; no private fixtures).

- Prior: Extended synthetic offline end-to-end pipeline regressions for vision_validator.audit_data (fail-closed TypeError on non-dict data; returns advisory error dict on malformed grid_size; advisory chain to occupancy_mask on pure in-memory synthetic data confirming vision_classification_verified/gameplay_colour_mapping_verified/gameplay_taps_enabled remain False, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

**1522 tests ran, 0 failures, 17 skipped**

## Safety invariants verified offline

- `game_taps_enabled` remains false across synthetic and unit paths
- Modules that emit advisory reports do not claim `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError behaviour is exercised for malformed inputs in key modules before any filesystem or network access
- 17 unit tests remain skipped because private Level 39 / conveyor evidence fixtures are not present in the public repository
