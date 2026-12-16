Last updated: 2026-12-16 (reliability-offline-hardening-2026-11; add synthetic geometry-reachability-occupancy advisory chain; verified 1637-test baseline, 0 failures, 17 skipped)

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
- Latest: Added synthetic geometry-reachability-occupancy advisory chain. Chains geometry_validation.validate_calibration to reachability_auditor.trace_lane and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (actual_firing_verified and gameplay_access_enabled remain False, lane report has no gameplay flags, occupancy provisional verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1637 tests.

- Latest: Added synthetic identity-snapshot-occupancy advisory chain. Chains identity_tracker.validate_observations to snapshot_sync.synchronise_audit and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (identity errors empty only with explicit verified=True, snapshot sync game_taps_enabled False with warning, occupancy provisional verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1637 tests.

- Latest: Added synthetic resource-readiness-occupancy advisory chain. Chains resource_manager.ResourceManager status/mode control to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/diagnostic outputs only (PLAY mode blocked, autonomous_play_ready False, game_taps_enabled False), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/PermissionError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1633 tests.

- Latest: Added synthetic orchestration evidence-status advisory chain. Chains orchestration.evidence_status to occupancy_mask.build_occupancy_mask on pure in-memory synthetic evidence dicts. Confirms advisory/structural outputs only (game_taps_enabled and actions_performed remain False, evidence_gate_passed False on incomplete evidence), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1631 tests.


- Latest: Added synthetic persistent-transition-occupancy advisory chain. Chains persistent_transition.persistent_transition to occupancy_mask.build_occupancy_mask on pure in-memory synthetic RGB observations and board. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1629 tests.

- Latest: Added synthetic edge-transition-occupancy advisory chain. Chains edge_change_guard.inspect_edge_changes to board_transition_auditor.audit_transition and occupancy_mask.build_occupancy_mask on pure in-memory synthetic boards. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1623 tests.

- Latest: Added synthetic dynamic-board lane-to-occupancy advisory chain. Chains dynamic_board_simulator.inspect_lane to region_graph.build_region_graph and occupancy_mask.build_occupancy_mask on pure in-memory synthetic GameState data. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1623 tests.


- Latest: Added synthetic conveyor identity-consistency-geometry advisory chain. Chains conveyor_identity_matcher validators to conveyor_consistency_auditor.build_consistency_report and conveyor_geometry.calculate_firing_geometry on pure in-memory synthetic data. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1623 tests.


- Latest: Added synthetic geometry-to-firing advisory chain. Chains conveyor_geometry.calculate_firing_geometry to firing_adapter.evaluate_lane_target and firing_evaluator.trace_firing_path on pure in-memory synthetic data. Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1615 tests.

- Latest: Added synthetic color-topology-to-region-graph advisory chain. Chains color_topology.analyze_board to region_graph.build_region_graph and occupancy_mask on pure in-memory synthetic boards. Confirms structural/advisory outputs only, cell-count consistency between topology components and region graph regions, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed boards. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1615 tests.

- Latest: Added synthetic region-detector-to-components advisory chain. Chains region_detector.find_connected_regions to color_components.find_components and occupancy_mask on pure in-memory synthetic boards. Confirms structural/advisory outputs only, cell-count consistency between non-background regions and components, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed boards. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1610 tests.

- Latest: Extended synthetic offline end-to-end pipeline with region_detector.find_connected_regions chained to color_components.find_components and occupancy_mask on pure in-memory synthetic boards. Confirms regions and components remain structural/advisory (no verified or gameplay flags claimed), component cell counts consistent with board, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed boards. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1610 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for ammo_reconciliation, colour_mapping_auditor and occupancy_mask multi-module advisory chain. Confirms advisory results (verified only with explicit confirmation, gameplay_verified/gameplay_taps_enabled remain false), inputs not mutated, occupancy provisional, GAME_TAPS_ENABLED remains False, fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1607 tests.

(Truncated for brevity in this update; full prior history remains in previous commits. See git log for complete reliability notes.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-16):

**1637 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## 5. Documentation
- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the verified test baseline
- Safety invariants (no gameplay taps, no fabricated device results) documented and enforced in tests

## Honest blockers (require human / device evidence)
1. Real Android device screenshots, timings, and failure modes under Termux
2. Human-reviewed ground-truth labels for shooters, colours, ammunition, bonded groups
3. Private Level 39 / conveyor fixtures for the 17 currently skipped evidence-gated tests
4. Live-game conveyor timing and tile-removal semantics (cannot be fully validated offline)
