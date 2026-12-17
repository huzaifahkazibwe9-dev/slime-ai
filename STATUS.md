Last updated: 2026-12-18 (reliability-offline-hardening-2026-11; add synthetic geometry-validation-readiness-occupancy advisory chain; verified 1702-test baseline, 0 failures, 17 skipped)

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
- Latest: Added synthetic geometry-validation-readiness-occupancy advisory chain. Chains geometry_validation.validate_calibration to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms geometry validation remains advisory (actual_firing_verified and gameplay_access_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1702 tests.

- Latest: Added synthetic decision-planner-readiness-occupancy advisory chain. Chains decision_planner.plan_next_decision to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms decision planning remains advisory (gameplay_verified, game_taps_enabled and actions_performed remain false; ordinary_move_evidence_gated true), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1698 tests.

- Latest: Added synthetic dynamic-multi-batch-readiness-occupancy advisory chain. Chains dynamic_multi_batch.simulate_dynamic_multi_batch to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms dynamic multi-batch simulation remains advisory (evidence_verified, live_execution_allowed, gameplay_actions_performed and game_taps_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1698 tests.

- Latest: Added synthetic capacity-aware-evolving-planner-readiness-occupancy advisory chain. Chains capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms capacity-aware evolving planning remains advisory (evidence_verified, live_execution_allowed, gameplay_actions_performed and game_taps_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1692 tests.

- Latest: Added synthetic evolving-board-planner-readiness-occupancy advisory chain. Chains evolving_board_planner.plan_evolving_board to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms evolving planning remains advisory (evidence_verified, live_execution_allowed, gameplay_actions_performed and game_taps_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1692 tests.

- Latest: Added synthetic snapshot-sync-bundle-readiness-occupancy advisory chain. Chains snapshot_sync.synchronise_bundle to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms synchronise_bundle remains advisory (game_taps_enabled and actions_performed remain false even when synchronised; planning_allowed_by_sync never enables taps; mismatched provenance stays advisory), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1692 tests.

- Latest: Added synthetic planning-gate-readiness-occupancy advisory chain. Chains planning_gate.evaluate_planning to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms planning evaluation remains advisory (gameplay_verified, game_taps_enabled and actions_performed remain false; planning_evidence_verified false on incomplete evidence; decision NO_VERIFIED_PLANNING_CANDIDATES), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1685 tests.

- Latest: Added synthetic reachability-readiness-occupancy advisory chain. Chains reachability_auditor.trace_lane to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms reachability lane analysis remains advisory (structural status report only; no gameplay_verified or game_taps_enabled claimed), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1683 tests.

- Latest: Added synthetic board-transition-readiness-occupancy advisory chain. Chains board_transition_auditor.audit_transition to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms board transition audit remains advisory (structural valid report only; no gameplay_verified or game_taps_enabled claimed), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1681 tests.

- Latest: Added synthetic observation-readiness-occupancy advisory chain. Chains observation_pipeline.evaluate_observations to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms observation evaluation remains advisory (transition_verified, tile_removals_verified and game_taps_enabled remain false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1677 tests.

- Latest: Added synthetic storage-readiness-occupancy advisory chain. Chains storage_rule_audit.audit_storage_rules to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms storage rule audit remains advisory (live_execution_enabled and gameplay_rule_verified remain false, reactivation_policy UNVERIFIED_KEEP_DISABLED), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1675 tests.

(Truncated for brevity; full prior history remains in previous commits.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-17):

**1702 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## 5. Documentation
- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the verified test baseline
- Safety invariants (no gameplay taps, no fabricated device results) documented and enforced in tests

## Honest blockers (require human / device evidence)
1. Real Android device screenshots, timings, and failure modes under Termux
2. Human-reviewed ground-truth labels for shooters, colours, ammunition, bonded groups
3. Private Level 39 / conveyor fixtures for the 17 currently skipped evidence-gated tests
4. Live-game conveyor timing and tile-removal semantics (cannot be fully validated offline)
