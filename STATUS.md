Last updated: 2026-12-17 (reliability-offline-hardening-2026-11; add synthetic firing-region-occupancy advisory chain; verified 1652-test baseline, 0 failures, 17 skipped)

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

- Latest: Added synthetic firing-region-occupancy advisory chain. Chains firing_simulator.simulate to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulate uses private copy (original board unchanged), regions are structural only (no verification flags), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1652 tests.

- Latest: Added synthetic powerups-resource-transition advisory chain. Chains powerups.PowerUpInventory.purchase_plan / describe_power_up_use to resource_manager.ResourceManager mode control (ANALYSE/PLAY blocked) and board_transition_auditor.audit_transition on pure in-memory synthetic data. Confirms purchase/use advisory only (purchase_performed and game_action_performed remain False), PLAY mode PermissionError, transition report advisory (valid with one removal, no gameplay flags claimed), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError/PermissionError on malformed or disallowed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1650 tests.
- Latest: Added synthetic board-transition-resource-occupancy advisory chain. Chains board_transition_auditor.audit_transition to resource_manager.ResourceManager mode control (ANALYSE/PLAY blocked) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms transition report advisory only (valid with one removal, no gameplay flags claimed), PLAY mode PermissionError, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1650 tests.

- Latest: Added synthetic ammo-resource-occupancy advisory chain. Chains ammo_reconciliation.reconcile_simulated_ammo to resource_manager.ResourceManager mode control (ANALYSE/PLAY blocked) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms ammo status advisory only, PLAY mode PermissionError, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1650 tests.

- Latest: Added synthetic ammo-conservation-occupancy advisory chain. Chains ammo_reconciliation.reconcile_simulated_ammo (and validate_ammo_observation) to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms conservation status is advisory only (no gameplay claims), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs to validators. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1647 tests.

- Latest: Added synthetic conveyor-tick-occupancy advisory chain. Chains conveyor_simulator.create_simulator / select_group / tick / report to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulator advances only as expected for the synthetic tick, occupancy provisional (verified=False), inputs not mutated beyond the simulator's own state, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1647 tests.

- Latest: Added synthetic solver-region-occupancy advisory chain. Chains solver.simulate_shot to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulation mutates only as expected for the shot, regions structural, occupancy provisional (verified=False), inputs not mutated beyond the shot, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1645 tests.

- Latest: Added synthetic observation-region-occupancy advisory chain. Chains observation_pipeline.evaluate_observations to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (transition_verified, game_taps_enabled, tile_removals_verified remain false), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1644 tests.

(Truncated for brevity; full prior history remains in previous commits.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-16):

**1652 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## 5. Documentation
- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the verified test baseline
- Safety invariants (no gameplay taps, no fabricated device results) documented and enforced in tests

## Honest blockers (require human / device evidence)
1. Real Android device screenshots, timings, and failure modes under Termux
2. Human-reviewed ground-truth labels for shooters, colours, ammunition, bonded groups
3. Private Level 39 / conveyor fixtures for the 17 currently skipped evidence-gated tests
4. Live-game conveyor timing and tile-removal semantics (cannot be fully validated offline)
