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
- Latest: Added synthetic geometry-reachability-occupancy advisory chain. Chains geometry_validation.validate_calibration to reachability_auditor.trace_lane and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (actual_firing_verified and gameplay_access_enabled remain False, lane report has no gameplay flags, occupancy provisional verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1637 tests.

- Latest: Added synthetic identity-snapshot-occupancy advisory chain. Chains identity_tracker.validate_observations to snapshot_sync.synchronise_audit and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (identity errors empty only with explicit verified=True, snapshot sync game_taps_enabled False with warning, occupancy provisional verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1637 tests.

- Latest: Added synthetic resource-readiness-occupancy advisory chain. Chains resource_manager.ResourceManager status/mode control to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/diagnostic outputs only (PLAY mode blocked, autonomous_play_ready False, game_taps_enabled False), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/PermissionError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1633 tests.

- Latest: Added synthetic orchestration evidence-status advisory chain. Chains orchestration.evidence_status to occupancy_mask.build_occupancy_mask on pure in-memory synthetic evidence dicts. Confirms advisory/structural outputs only (game_taps_enabled and actions_performed remain False, evidence_gate_passed False on incomplete evidence), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1631 tests.


- Latest: Added synthetic persistent-transition-occupancy advisory chain. Chains persistent_transition.persistent_transition to occupancy_mask.build_occupancy_mask on pure in-memory synthetic RGB observations and board. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1629 tests.

- Latest: Added synthetic edge-transition-occupancy advisory chain. Chains edge_change_guard.inspect_edge_changes to board_transition_auditor.audit_transition and occupancy_mask.build_occupancy_mask on pure in-memory synthetic boards. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1623 tests.

- Latest: Added synthetic dynamic-board lane-to-occupancy advisory chain. Chains dynamic_board_simulator.inspect_lane to region_graph.build_region_graph and occupancy_mask.build_occupancy_mask on pure in-memory synthetic GameState data. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1620 tests.


- Latest: Added synthetic conveyor identity-consistency-geometry advisory chain. Chains conveyor_identity_matcher validators to conveyor_consistency_auditor.build_consistency_report and conveyor_geometry.calculate_firing_geometry on pure in-memory synthetic data. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1620 tests.


- Latest: Added synthetic geometry-to-firing advisory chain. Chains conveyor_geometry.calculate_firing_geometry to firing_adapter.evaluate_lane_target and firing_evaluator.trace_firing_path on pure in-memory synthetic data. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1620 tests.

- Latest: Added synthetic color-topology-to-region-graph advisory chain. Chains color_topology.analyze_board to region_graph.build_region_graph and occupancy_mask on pure in-memory synthetic boards. Confirms structural/advisory outputs only, cell-count consistency between topology components and region graph regions, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed boards. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1620 tests.

- Latest: Added synthetic region-detector-to-components advisory chain. Chains region_detector.find_connected_regions to color_components.find_components and occupancy_mask on pure in-memory synthetic boards. Confirms structural/advisory outputs only, cell-count consistency between non-background regions and components, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed boards. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1610 tests.

- Latest: Extended synthetic offline end-to-end pipeline with region_detector.find_connected_regions chained to color_components.find_components and occupancy_mask on pure in-memory synthetic boards. Confirms structural/advisory outputs only, cell-count consistency, inputs not mutated, occupancy provisional, GAME_TAPS_ENABLED remains False, fail-closed on malformed boards. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1610 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for ammo_reconciliation, colour_mapping_auditor and occupancy_mask multi-module advisory chain. Confirms advisory results (verified only with explicit confirmation, gameplay_verified/gameplay_taps_enabled remain false), inputs not mutated, occupancy provisional, GAME_TAPS_ENABLED remains False, fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1607 tests.

(See prior commits for the full chronological baseline history.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-16):

**1637 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## Safety

- `GAME_TAPS_ENABLED` remains False in all offline paths
- No module claims `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules
