- Latest: Added synthetic dynamic-multi-batch-readiness-occupancy advisory chain. Chains dynamic_multi_batch.simulate_dynamic_multi_batch to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms dynamic multi-batch simulation remains advisory (evidence_verified, live_execution_allowed, gameplay_actions_performed and game_taps_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1696 tests.


- Latest: Added synthetic capacity-aware-evolving-planner-readiness-occupancy advisory chain. Chains capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms capacity-aware evolving planning remains advisory (evidence_verified, live_execution_allowed, gameplay_actions_performed and game_taps_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1692 tests.


- Latest: Added synthetic evolving-board-planner-readiness-occupancy advisory chain. Chains evolving_board_planner.plan_evolving_board to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms evolving planning remains advisory (evidence_verified, live_execution_allowed, gameplay_actions_performed and game_taps_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1692 tests.

- Latest: Added synthetic snapshot-sync-bundle-readiness-occupancy advisory chain. Chains snapshot_sync.synchronise_bundle to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms synchronise_bundle remains advisory (game_taps_enabled and actions_performed remain false even when synchronised; planning_allowed_by_sync never enables taps; mismatched provenance stays advisory), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1692 tests.

- Latest: Added synthetic planning-gate-readiness-occupancy advisory chain. Chains planning_gate.evaluate_planning to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms planning evaluation remains advisory (gameplay_verified, game_taps_enabled and actions_performed remain false; planning_evidence_verified false on incomplete evidence; decision NO_VERIFIED_PLANNING_CANDIDATES), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1685 tests.

- Latest: Added synthetic reachability-readiness-occupancy advisory chain. Chains reachability_auditor.trace_lane to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms reachability lane analysis remains advisory (structural status report only; no gameplay_verified or game_taps_enabled claimed), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1683 tests.

- Latest: Added synthetic board-transition-readiness-occupancy advisory chain. Chains board_transition_auditor.audit_transition to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms board transition audit remains advisory (structural valid report only; no gameplay_verified or game_taps_enabled claimed), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1681 tests.

- Latest: Added synthetic colour-mapping-readiness-occupancy advisory chain. Chains colour_mapping_auditor.audit to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms colour mapping audit remains advisory (gameplay_verified and gameplay_taps_enabled remain false, results[].verified false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1679 tests.

# Offline Validation Guide

This document describes the supported offline validation path for Slime AI.
It does **not** claim device validation or gameplay verification.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt` (`Pillow`, `numpy`)
- No live game interaction is performed by any command below

## Quick offline checks
- Latest: Added synthetic observation-readiness-occupancy advisory chain. Chains observation_pipeline.evaluate_observations to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms observation evaluation remains advisory (transition_verified, tile_removals_verified and game_taps_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1679 tests.

- Latest: Added synthetic storage-readiness-occupancy advisory chain. Chains storage_rule_audit.audit_storage_rules to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms storage rule audit remains advisory (live_execution_enabled and gameplay_rule_verified remain false, reactivation_policy UNVERIFIED_KEEP_DISABLED), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1675 tests.

(Truncated for brevity; full prior history remains in previous commits.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-17):

**1696 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## Safety

- `GAME_TAPS_ENABLED` remains False in all offline paths
- No module claims `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules
