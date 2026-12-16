Last updated: 2026-12-16 (reliability-offline-hardening-2026-11; add synthetic observation-region-occupancy advisory chain; verified 1644-test baseline, 0 failures, 17 skipped)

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
- Latest: Added synthetic observation-region-occupancy advisory chain. Chains observation_pipeline.evaluate_observations to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (transition_verified, game_taps_enabled, tile_removals_verified remain false), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1644 tests.

- Latest: Added synthetic timeline-color-occupancy advisory chain. Chains conveyor_timeline.build_timeline_report to color_matcher.build_color_match_report and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (identity_verified, gameplay_taps_enabled, timestamps_known, confirmed_targets, gameplay_colour_mapping_verified remain false), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1643 tests.

- Latest: Added synthetic firing-colour-occupancy advisory chain. Chains firing_evaluator.evaluate_firing_target to colour_mapping_auditor.audit and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (no gameplay flags claimed as true), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1643 tests.

- Latest: Added synthetic color-components-topology-occupancy advisory chain. Chains color_components.find_components to color_topology.analyze_board and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms structural/advisory outputs only (gameplay_verified and game_taps_enabled remain False), cell-count consistency between components and topology, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed boards. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1643 tests.

- Latest: Added synthetic geometry-reachability-occupancy advisory chain. Chains geometry_validation.validate_calibration to reachability_auditor.trace_lane and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (actual_firing_verified and gameplay_access_enabled remain False, lane report has no gameplay flags, occupancy provisional verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1637 tests.

(Truncated for brevity; full prior history remains in previous commits.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-16):

**1644 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## 5. Documentation
- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the verified test baseline
- Safety invariants (no gameplay taps, no fabricated device results) documented and enforced in tests

## Honest blockers (require human / device evidence)
1. Real Android device screenshots, timings, and failure modes under Termux
2. Human-reviewed ground-truth labels for shooters, colours, ammunition, bonded groups
3. Private Level 39 / conveyor fixtures for the 17 currently skipped evidence-gated tests
4. Live-game conveyor timing and tile-removal semantics (cannot be fully validated offline)
