# Slime AI — Offline Milestone Status

Last updated: 2026-12-09 (reliability-offline-hardening-2026-11; added synthetic fail-closed regressions for color_matcher.build_color_match_report; previous geometry_validation coverage retained)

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
- Latest verified local baseline (2026-12-09): ****1389 tests ran, 0 failures, 17 skipped**** (python -m unittest discover)
- Extended CI matrix in `.github/workflows/tests.yml` to Python 3.10, 3.11, 3.12 and 3.14 so the full offline unit suite is validated on all supported versions (no code changes)
- Added synthetic fail-closed regressions for level_loader.load_level covering non-integer/negative/zero levels, non-path-like observation/shooter paths, missing default Level 39 vision data (FileNotFoundError), nonexistent observation paths, and directory observation paths (IsADirectoryError; no private fixtures)
- Added synthetic positive-path regression for screenshot_ingestor.extract_board confirming well-formed provisional board output from a uniform synthetic image and absence of any gameplay_verified or tap-enabling keys (tempfile only; no private fixtures)
- Added synthetic solver-shot regression confirming a matching shot on a provisional board structure decreases ammunition and removes the matching pixel while keeping taps disabled (in-memory only)
- Added synthetic fail-closed regressions for extract_board rejecting invalid grid_size (non-list, wrong length, non-positive, bool, float) and invalid bounds (wrong length, non-finite, unordered, out-of-range) (tempfile only; no private fixtures)
- Extended synthetic safety-invariants regression to confirm command_dispatcher.TAP_ENABLED and controller.tap_enabled remain False
- Added synthetic fail-closed regressions for screenshot_ingestor.extract_board covering truncated PNG headers (UnidentifiedImageError) and calibration bounds that exceed image dimensions (ValueError before full analysis; tempfile only; no private fixtures)
- Added synthetic fail-closed and positive-path regressions for conveyor_timeline.build_timeline_report (non-dict observations, invalid keys/items, missing positions, invalid ammo types/values; advisory report keeps taps disabled and identity unverified; in-memory only; no private fixtures)
- Added synthetic fail-closed regressions for screenshot_diff.compare rejecting directory paths (IsADirectoryError/OSError) and truncated PNG headers (UnidentifiedImageError; tempfile only; no private fixtures)
- Made storage_rule_audit.audit_storage_rules resilient to OSError on diagnostic report write so that sandbox or filesystem issues do not abort the safety audit; the report still documents the write failure and all checks remain enforced (no private fixtures)
- Added synthetic status-path regressions for evidence_coordinator.audit_transition covering INTERIOR_CHANGE_REQUIRES_REVIEW, EDGE_CHANGE_REQUIRES_REVIEW, SUSPICIOUS_EDGE_ONLY_CHANGE, and is_edge rejection of undersized boards (in-memory only; no private fixtures)
- Added synthetic fail-closed regression for evidence_coordinator.coordinate rejecting directory paths (IsADirectoryError/OSError/FileNotFoundError; tempfile only; no private fixtures)
- Added synthetic fail-closed edge-case regressions for capture_provenance.parse_aware_capture_timestamp and validate_capture_session_id (non-string, empty, invalid formats; in-memory only; no private fixtures)
- Added synthetic regression confirming occupancy_mask.build_occupancy_mask and region_graph.build_region_graph keep verified/gameplay flags false on synthetic boards (in-memory only; no private fixtures)
- Added synthetic regression confirming color_topology.analyze_board keeps gameplay_verified, pixel_removal_verified, and game_taps_enabled false on a synthetic rectangular board of non-empty string labels (in-memory only; no private fixtures)
- Added synthetic safety regression for board_transition_auditor.audit_transition confirming valid and invalid transition reports never claim gameplay_verified, pixel_removal_verified, or game_taps_enabled True, and do not mutate inputs (in-memory only; no private fixtures)
- Added comprehensive AST-based safety regression scanning all non-test Python modules to confirm no production source assigns True to safety-critical tap or verification flags (source read only; no private fixtures or execution)
- Added synthetic safety regression confirming ammo_reconciliation.validate_ammo_observation stays unverified without explicit user confirmation and edge_confidence.analyze_board keeps tile_removals_verified, board_transition_verified, and game_taps_enabled false on synthetic boards (in-memory only; no private fixtures)
- Added additional synthetic fail-closed and safety regressions for ammo_reconciliation.validate_ammo_observation and reconcile_simulated_ammo (rejects non-string/empty position, non-dict observations, non-integer/negative counts; never claims verified without full provenance; consistent/mismatch results stay advisory with no gameplay/tap flags; in-memory only; no private fixtures)
- Added synthetic fail-closed regressions for geometry_validation.validate_calibration (non-dict, missing/invalid verified_by_user, invalid image_size/board_grid; in-memory only; no private fixtures)

- Added synthetic fail-closed and safety regressions for color_matcher.build_color_match_report (rejects non-dict inputs, invalid thresholds, empty/non-rectangular/invalid raw_rgb, malformed shooters/ammo; advisory report keeps confirmed_targets, gameplay_colour_mapping_verified, and game_taps_enabled false; does not mutate inputs; in-memory only; no private fixtures)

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
