Last updated: 2026-12-16 (reliability-offline-hardening-2026-11; add synthetic multi-module advisory pipeline regression chaining occupancy, region graph, colour components and edge confidence; verified 1603-test baseline, 0 failures, 17 skipped)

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

- Latest: Extended synthetic offline end-to-end pipeline regressions for occupancy_mask.build_occupancy_mask. Confirms provisional occupancy (verified=False), fail-closed on malformed nested/non-string/whitespace cells, single-cell/all-None/large-board edges, source not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1599 tests. (Superseded by 1600-test ResourceManager edge regressions above.)

## 4. Reliability
- Latest: Extended synthetic offline end-to-end pipeline with a multi-module advisory chain (occupancy_mask.build_occupancy_mask, region_graph.build_region_graph, color_components.find_components, edge_confidence.analyze_board) on pure in-memory synthetic boards. Confirms all outputs remain provisional/advisory (verified, tile_removals_verified, board_transition_verified and game_taps_enabled remain false), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed boards. No private fixtures. Offline/advisory only. Updates baseline to 1603 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for ResourceManager mode transitions. Confirms case-insensitive ANALYSE/LEARN, PLAY blocked while taps disabled, pause blocks all can_process, PAUSED exit only via resume/stop to IDLE, empty/whitespace mode rejection, unknown tasks return False; status never claims taps/background/timer; advisory chain to occupancy_mask confirming provisional occupancy, source not mutated, GAME_TAPS_ENABLED remains False. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1600 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for firing_observation.validate_observation. Confirms advisory (False, msg) results for semantic rejections (unknown position, wrong direction/lane, no ammo decrease, out-of-board, unconfirmed, malformed cell, non-int coordinates) without claiming consistency/verification; additional fail-closed TypeError on whitespace position_id and bool ammo; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, source board not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1595 tests.

(Truncated for brevity in this update; full prior history remains in previous commits. See git log for complete reliability notes.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-16):

**1603 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## 5. Documentation
- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the verified test baseline
- Safety invariants (no gameplay taps, no fabricated device results) documented and enforced in tests

## Honest blockers (require human / device evidence)
1. Real Android device screenshots, timings, and failure modes under Termux
2. Human-reviewed ground-truth labels for shooters, colours, ammunition, bonded groups
3. Private Level 39 / conveyor fixtures for the 17 currently skipped evidence-gated tests
4. Live-game conveyor timing and tile-removal semantics (cannot be fully validated offline)
