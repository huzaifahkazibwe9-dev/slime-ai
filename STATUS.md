# Slime AI — Offline Milestone Status

Last updated: 2026-12-10 (reliability-offline-hardening-2026-11; extended synthetic offline end-to-end pipeline with persistent_transition on pure in-memory RGB observations; verified 1466-test baseline)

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

- Screenshot ingestion → board perception → conveyor simulation → planning → solver evaluation path exists
- Evidence gates and provenance checks are in place
- Dry-run orchestration is implemented
- Remaining work: tighter fixture coverage, clearer failure modes when evidence is incomplete, more regression tests around the full offline pipeline
- Note: 17 unit tests are currently skipped because private Level 39 / conveyor evidence fixtures are not present in the public repository

## 4. Reliability
**Status: Partial**

- Large number of unit tests already exist
- Safety flags (game taps disabled) are consistently enforced
- Data-integrity and fail-closed behaviour is strong in many modules
- `docs/OFFLINE_VALIDATION.md` documents offline test/diagnostic commands
- Extended synthetic offline end-to-end pipeline regressions (test_offline_synthetic_pipeline.py) to also chain persistent_transition on pure in-memory synthetic RGB observations; confirms tile_removals_verified / board_transition_verified / game_taps_enabled remain false, correct no-change/interior classification, inputs not mutated, and fail-closed TypeError/ValueError on invalid observations (non-dict, bool channels, mismatched dimensions/grid). No private fixtures.
- Latest verified local baseline (2026-12-10): ****1466 tests ran, 0 failures, 17 skipped (after chaining persistent_transition into the synthetic offline pipeline on pure in-memory RGB observations; confirms tile_removals_verified / board_transition_verified / game_taps_enabled remain false, inputs not mutated, and fail-closed TypeError/ValueError on invalid data) on top of the prior 1465-test baseline)**** (python -m unittest discover)
- Extended synthetic offline end-to-end pipeline regressions (test_offline_synthetic_pipeline.py) to also chain rgb_transition_audit.audit_rgb on pure in-memory synthetic RGB observations; confirms visual_transition_verified / tile_removals_verified / game_taps_enabled remain false, correct classification of no-change and interior changes, inputs not mutated, and fail-closed TypeError/ValueError on invalid RGB data (non-dict, bool/nan channels, mismatched dimensions). No private fixtures.
- Extended synthetic offline end-to-end pipeline with observation_region_audit.audit_observation chained to occupancy_mask on a pure in-memory synthetic screenshot observation (advisory region report with all verification and gameplay flags false, inputs not mutated, fail-closed on incomplete/invalid observation data). No private fixtures.
- Extended synthetic offline end-to-end pipeline with evidence_coordinator.audit_transition chained to occupancy_mask on a pure in-memory board (interior change requires review, transition_verified and game_taps_enabled remain false, inputs not mutated, occupancy provisional). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (test_offline_synthetic_pipeline.py) to also chain color_topology.analyze_board on a fully-filled pure in-memory board; confirms gameplay_verified / game_taps_enabled / pixel_removal_verified remain false, all cells accounted for, inputs not mutated, and fail-closed TypeError/ValueError on invalid inputs (None cells, empty labels, non-strings). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (test_offline_synthetic_pipeline.py) to also chain occupancy_mask.build_occupancy_mask on a mixed occupied/background/None pure in-memory board; confirms verified remains false, foreground counts and mask correct, inputs not mutated, and fail-closed TypeError/ValueError on invalid inputs (non-list, empty, non-rectangular, non-string/empty cells). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (test_offline_synthetic_pipeline.py) to also chain readiness_coordinator.assess on pure in-memory GameState with empty evidence; confirms game_taps_enabled and autonomous_play_ready remain false, live execution blockers present, no board mutation, and fail-closed TypeError on invalid inputs. No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (test_offline_synthetic_pipeline.py) to also chain board_transition_auditor.audit_transition on pure in-memory boards; confirms valid removal-only transitions, no board mutation, rejection of added/recoloured tiles, and fail-closed TypeError/ValueError. No private fixtures.
- Added synthetic fail-closed regressions for firing_evaluator.trace_firing_path and evaluate_firing_target (valid advisory paths, no board mutation, rejects non-GameState / bad entry_cell / unsupported direction / bad shooter_colour; in-memory only; no private fixtures).
- Aligned synthetic CLI fixture in test_reachability_auditor so board_snapshot_id is consistent with snapshot_id (satisfies existing fail-closed identity check without weakening it).
- Added synthetic fail-closed regressions for reachability_auditor.audit / _audit_core (rejects non-dict board_data/calibration/observations with clear TypeError; rejects missing or non-list board; rejects unverified calibration; empty-shooters path keeps game_taps_enabled and gameplay_verified false; in-memory only; no private fixtures).
- Added synthetic fail-closed regressions for conveyor_consistency_auditor.build_consistency_report (valid advisory report with safety flags false, rejects non-dict timeline/original, invalid keys/items, non-list snapshots, invalid ammo including bool/float/negative, accepts zero ammo, inputs not mutated, error paths keep flags false; in-memory only; no private fixtures).
- Added synthetic fail-closed regressions for conveyor_timeline.build_timeline_report (valid advisory report with safety flags false, rejects non-dict observations / non-string keys / non-dict items / missing positions / invalid ammo including bool and float / negative, accepts zero ammo, inputs not mutated; in-memory only; no private fixtures).
- Added synthetic fail-closed regressions for accessibility_auditor (rejects non-GameState, non-dict observations; safety flags remain false; in-memory only; no private fixtures).
- Extended CI matrix in `.github/workflows/tests.yml` to Python 3.10, 3.11, 3.12 and 3.14
- Added synthetic fail-closed and safety regressions for color_matcher.build_color_match_report (valid structure, safety flags always false, invalid board/shooter/threshold/rgb/ammo/id inputs, zero-ammo and empty-shooters paths; in-memory only; no private fixtures)
- Added extra synthetic fail-closed regressions for screenshot_diff.board_geometry and colour_difference (NaN/inf/negative rejection, list/tuple acceptance, bool/None rejection); confirmed compare never claims verification. Tempfile only; no private fixtures.
- Prior work on this branch includes extensive synthetic fail-closed and safety regressions across planners, auditors, vision, colour mapping, occupancy, board transitions, ammo reconciliation, annotation validation, geometry, reachability, GameState, evidence_coordinator, and many other modules (in-memory only; no private fixtures)

---

## Current focus (this branch)

Priority order for offline-verifiable work:
1. Strengthen regression tests around evidence gates and provenance
2. Improve documentation of remaining offline gaps
3. Add or tighten fixtures for the end-to-end offline path
4. Keep STATUS.md accurate after every meaningful change

## Rules reminder
- Never enable gameplay taps or live automation
- Never fabricate device results or human labels
- Never claim 100% completion without evidence
- Work only on feature branches and open draft PRs

---
