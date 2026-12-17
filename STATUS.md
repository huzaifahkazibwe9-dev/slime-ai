Last updated: 2026-12-17 (reliability-offline-hardening-2026-11; add synthetic storage-readiness-occupancy advisory chain; verified 1675-test baseline, 0 failures, 17 skipped)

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
- Latest: Added synthetic storage-readiness-occupancy advisory chain. Chains storage_rule_audit.audit_storage_rules to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms storage rule audit remains advisory (live_execution_enabled and gameplay_rule_verified remain false, reactivation_policy UNVERIFIED_KEEP_DISABLED), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1675 tests.

- Latest: Added synthetic ammo-readiness-occupancy advisory chain. Chains ammo_reconciliation.validate_ammo_observation / reconcile_simulated_ammo to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms ammo observation remains advisory (verified only with explicit user confirmation, never upgrades to gameplay), reconciliation returns status dict (does not imply verified play), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1673 tests.

- Latest: Added synthetic conveyor-readiness-occupancy advisory chain. Chains conveyor_simulator.create_simulator / report to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms conveyor simulation remains advisory (simulation_only true, live_actions_performed and live_taps_enabled false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1673 tests.

- Latest: Added synthetic powerup-sequential-readiness-occupancy advisory chain. Chains powerup_planner.evaluate_powerup_candidates to sequential_firing_simulator.simulate_sequence to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms power-up evaluation remains advisory (game_action_performed false, state and inventory unchanged), sequential simulation uses private copy (original board unchanged), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs (with invalid inventory returning an advisory invalid-state dict). Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1669 tests.

- Latest: Added synthetic powerup-readiness-occupancy advisory chain. Chains powerup_planner.evaluate_powerup_candidates to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms power-up evaluation remains advisory (game_action_performed false, state and inventory unchanged), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1667 tests.

- Latest: Added synthetic sequential-firing-readiness-occupancy advisory chain. Chains sequential_firing_simulator.simulate_sequence to readiness_coordinator.assess (using a derived incomplete firing dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulation uses private copy (original board unchanged), report is advisory, readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1665 tests.

- Latest: Added synthetic full-offline-pipeline advisory chain. Chains region_detector.find_connected_regions, occupancy_mask.build_occupancy_mask, planning_gate.evaluate_planning and annotation_validator.validate_annotation on pure in-memory synthetic data. Confirms regions are structural only, occupancy provisional (verified=False), planning remains evidence-gated with zero eligible candidates and all safety flags false, valid synthetic annotation is accepted but remains advisory (does not unlock planning or gameplay), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1661 tests.

- Latest: Added synthetic annotation-planning-occupancy advisory chain. Chains annotation_validator.validate_annotation to planning_gate.evaluate_planning and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms valid synthetic annotation is accepted but remains advisory (does not unlock planning or gameplay), planning result stays evidence-gated with zero eligible candidates and all safety flags false, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1660 tests.


- Latest: Added synthetic decision-region-occupancy advisory chain. Chains decision_planner.plan_next_decision to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms decision report is advisory only (gameplay_verified / game_taps_enabled / actions_performed remain False), regions are structural only, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1660 tests.

- Latest: Added synthetic geometry-validation-occupancy advisory chain. Chains geometry_validation.validate_calibration to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms incomplete calibration raises ValueError (not user-confirmed), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1658 tests.

- Latest: Added synthetic orchestration-occupancy advisory chain. Chains orchestration.evidence_status to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms evidence_gate_passed remains False on incomplete reports, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1657 tests.

- Latest: Added synthetic sequential-firing-region-occupancy advisory chain. Chains sequential_firing_simulator.simulate_sequence to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulate_sequence uses private copy (original board unchanged), regions are structural only (no verification flags), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1656 tests.

- Latest: Added synthetic edge-reachability-confidence-occupancy advisory chain. Chains edge_confidence.analyze_board to reachability_confidence.observation_confidence / annotate_report and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms edge report advisory (game_taps_enabled / tile_removals_verified / board_transition_verified false), observation_confidence structural only (boundary requires_confirmation, interior provisional; never confirmed from screenshots), annotate_report advisory (gameplay_verified and confidence_verification_enabled remain False), occupancy provisional (verified=False), board not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1654 tests.

(Truncated for brevity; full prior history remains in previous commits.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-17):

**1675 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## 5. Documentation
- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the verified test baseline
- Safety invariants (no gameplay taps, no fabricated device results) documented and enforced in tests

## Honest blockers (require human / device evidence)
1. Real Android device screenshots, timings, and failure modes under Termux
2. Human-reviewed ground-truth labels for shooters, colours, ammunition, bonded groups
3. Private Level 39 / conveyor fixtures for the 17 currently skipped evidence-gated tests
4. Live-game conveyor timing and tile-removal semantics (cannot be fully validated offline)
