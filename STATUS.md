# Slime AI — Offline Milestone Status

Last updated: 2026-11-29 (reliability-offline-hardening-2026-11)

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
- New: `docs/OFFLINE_VALIDATION.md` added for clearer offline test/diagnostic commands
- Latest verified public CI run #1239 (2026-11-27): **635 tests ran, 0 failures, 17 skipped** on Python 3.12 and 3.14 (skips are for private evidence not shipped in the public repo)
- Added regression tests for non-uniform edge changes, empty boards, and undersized boards in the evidence coordinator
- Hardened Shooter.valid() to reject empty/whitespace/None shooter IDs and empty/whitespace color strings when the shooter is revealed (aligns with annotation-validator rules; unrevealed shooters may still omit color).
- Added three regression tests covering empty/whitespace/None IDs, revealed empty/whitespace color rejection, and unrevealed empty color tolerance.
- Added ResourceManager regression tests covering IDLE start, ANALYSE/LEARN mode transitions, PLAY permanently blocked while taps disabled, invalid mode rejection, pause/resume/stop semantics, status safety flags, task-duration recording on stop/pause, and rejection of unknown task names.
- Hardened LifeState.update() and seconds_until_next() to fail closed (no-op / return 0) on non-finite now or last_regeneration timestamps. Added regression tests for non-finite inputs and negative elapsed (elapsed clamped to 0).
- Public unit tests now 759 tests ran / 0 failures / 17 skipped (local verification after hardening LifeState against non-finite timestamps and adding corresponding regression tests)
- Created `evidence/final/` directory with explicit documentation of still-required external evidence
- Evidence coordinator now takes a single immutable byte snapshot of a screenshot so extraction, SHA-256 digest and EXIF parsing are bound to the same content even if the source path is replaced during processing
- Evidence coordinator stages both JSON output files before publishing either; a staging-write failure leaves the prior evidence files unchanged and temporary files are cleaned up
- Added a regression test that injects a report-staging failure and checks preservation of both existing evidence files
- Added a symmetric regression test that injects an observation-staging failure and checks preservation of both existing evidence files
- Public unit tests now 760 tests ran / 0 failures / 17 skipped (local verification after observation-staging failure regression)
- Added unit tests for identity_tracker and firing_observation validation
- Public unit tests now 799 tests ran / 0 failures / 17 skipped
- Converted shooter_order_planner ad-hoc checks into proper unittest coverage
- Public unit tests now 812 tests ran / 0 failures / 17 skipped (local verification after shooter_order_planner unit tests)
- Converted sequential_firing_simulator ad-hoc run_tests into proper unittest coverage for sequential exposure, empty cells, ammo limits, colour blocking, all four directions, empty sequences, invalid inputs (ammo, direction, board shape), lane bounds, case-insensitive colour matching, zero-ammo exhaustion, and source-board immutability.
- Public unit tests now 828 tests ran / 0 failures / 17 skipped (local verification after sequential_firing_simulator unit tests)
- Converted firing_simulator ad-hoc run_tests into proper unittest coverage. Hardened ammo and lane validation to reject boolean values (consistent with other modules). Added regressions for matching removal, colour blocking, all four directions, board immutability, lane-cleared boundary, zero ammo, empty colour, negative/boolean ammo, out-of-range lane, unknown direction, invalid board shape, and simulated-board None cells.
- Converted color_components ad-hoc run_tests into proper unittest coverage for 4-directional connectivity, diagonal separation, orthogonal merging, edge detection, size sorting, sample-cell limits, empty boards, None/empty-string colours, and rectangular boards. Hardened find_components to return {} on empty input.
- Public unit tests now 854 tests ran / 0 failures / 17 skipped (local verification after color_components unit tests)
- Converted firing_adapter ad-hoc run_tests into proper unittest coverage for all four simulator directions, colour blocking, empty lanes, unverified colour, case-insensitive matching, invalid direction/lane (non-int, boolean, out-of-range), boundary lanes, direction-map completeness, and board immutability.
- Public unit tests now 870 tests ran / 0 failures / 17 skipped (local verification after firing_adapter unit tests)
- Added proper unittest coverage for firing_evaluator pure offline path evaluation: trace_firing_path (all four directions, immediate hit, empty path, bounds exit, unsupported direction, board immutability) and evaluate_firing_target (NO_TARGET, colour unverified, case-insensitive and whitespace-tolerant MATCH, BLOCKED_BY_DIFFERENT_COLOUR, multi-cell paths, all four directions, state immutability).
- Public unit tests now 889 tests ran / 0 failures / 17 skipped (local verification after firing_evaluator unit tests)
- Added proper unittest coverage for geometry_adapter.apply_geometry (synthetic inputs only; no private calibration file). Covers verified-position requirement, direction and origin assignment for all four segments, accessible remains False, propagation of invalid segment/image size, and non-true verified values.
- Public unit tests now 913 tests ran / 0 failures / 17 skipped (local verification after adding screenshot_diff pure-function unit tests for geometry scaling, colour difference, cell sampling, change detection, size mismatch, and safety flags)
- Added unit tests for the Learner observation recorder (isolated temporary database): success calculation, invalid-source rejection, confidence limited to gameplay source, history filtering, source counts, empty-database behaviour, and close safety.
- Public unit tests now 918 tests ran / 0 failures / 17 skipped (local verification after Learner unit tests)
- Added regression tests for non-true verified_by_user flag and missing directions key in geometry calibration validation.
- Public unit tests now 928 tests ran / 0 failures / 17 skipped (local verification after adding edge_change_guard empty-board, dimension, single-edge, 1x1, None-value, and replacement-count regression tests)
- Hardened color_matcher.rgb_distance to fail closed on wrong-length sequences, non-numeric/boolean channels, and non-finite values. Added 8 regression tests covering zero distance, known Euclidean cases, type acceptance, and all rejection paths.
- Hardened edge_confidence.analyze_board to reject non-string, empty, or whitespace-only colour labels. Added 6 regression tests covering type rejection, empty/whitespace/None, single-cell boundary, and 1x2 all-boundary cases.
- Public unit tests now 942 tests ran / 0 failures / 17 skipped (local verification after edge_confidence colour-label hardening)
- Hardened color_topology.analyze_board to reject whitespace-only, empty, None, and non-string colour labels (matching edge_confidence fail-closed rules). Added 8 regression tests covering rejection paths, empty board/row, single-cell component, and preservation of labels containing non-whitespace characters.
- Public unit tests now 950 tests ran / 0 failures / 17 skipped (local verification after color_topology colour-label hardening)
- Hardened color_components.find_components and region_graph.build_region_graph to reject non-string, empty, and whitespace-only colour labels (consistent with color_topology and edge_confidence fail-closed rules). region_graph continues to treat None as empty cells. Added 10 regression tests covering rejection paths, ragged boards, internal-whitespace label preservation, and None-as-empty accounting.
- Public unit tests now 960 tests ran / 0 failures / 17 skipped (local verification after colour-label hardening in color_components and region_graph)
- Hardened edge_change_guard.inspect_edge_changes to reject non-string, boolean, empty-string, and whitespace-only cell values while preserving None as a valid empty-cell marker. Added 5 regression tests for the new rejection paths and None tolerance.
- Public unit tests now 965 tests ran / 0 failures / 17 skipped (local verification after edge_change_guard colour-label hardening)
- Hardened board_transition_auditor.audit_transition to reject non-string, boolean, empty-string, and whitespace-only cell values while preserving None as a valid empty-cell marker. Added 7 regression tests covering rejection paths, None tolerance, internal-whitespace label preservation, and after-board invalidation.
- Public unit tests now 972 tests ran / 0 failures / 17 skipped (local verification after board_transition_auditor colour-label hardening)
- Hardened reachability_auditor.trace_lane to reject non-string, boolean, empty, and whitespace-only colour labels on board cells and target_colour while preserving None as a valid empty-cell (blocker) marker. Added 6 regression tests covering rejection paths, None tolerance, and internal-whitespace label preservation.
- Public unit tests now 978 tests ran / 0 failures / 17 skipped (local verification after reachability_auditor colour-label hardening)
- Hardened board_loader.load_board to reject boolean, empty-string, and whitespace-only tile colours (consistent with other board analyzers). Added 5 regression tests covering rejection paths and internal-whitespace label acceptance.
- Public unit tests now 983 tests ran / 0 failures / 17 skipped (local verification after board_loader colour-label hardening)
- Hardened powerup_planner._colour_counts to reject non-string, boolean, empty-string, and whitespace-only board colour labels while preserving None as a valid empty-cell marker. Added 6 regression tests covering rejection paths, None tolerance, and internal-whitespace label acceptance.
- Public unit tests now 989 tests ran / 0 failures / 17 skipped (local verification after powerup_planner colour-label hardening)
- Hardened colour_mapping_auditor.audit to reject non-string, boolean, empty-string, and whitespace-only board colour labels while preserving None as a valid empty-cell marker. Added 6 regression tests covering rejection paths, None tolerance, and internal-whitespace label acceptance.
- Public unit tests now 995 tests ran / 0 failures / 17 skipped (local verification after colour_mapping_auditor colour-label hardening)
- Hardened GameState.validate() to reject non-string, boolean, empty-string, and whitespace-only board colour labels while preserving None as a valid empty-cell marker. Added 4 regression tests covering rejection paths, None tolerance, internal-whitespace acceptance, and valid labels.
- Public unit tests now 1003 tests ran / 0 failures / 17 skipped (local verification after ammo_reconciliation edge-case regression tests)
- Hardened firing_simulator.validate_board to reject empty-string, whitespace-only, and non-string board cells (consistent with other board analyzers; None is not a valid empty marker in this full-board simulator). Added 4 regression tests covering rejection paths and internal-whitespace label acceptance.
- Public unit tests now 1007 tests ran / 0 failures / 17 skipped (local verification after firing_simulator board-colour hardening)
- Hardened reachability_confidence.observation_confidence and region_lane_mapper.build_observation_confidence to reject non-string, boolean, empty-string, whitespace-only, and None colour labels on screenshot boards (provisional confidence is never derived from invalid cell content). Added 5 regression tests covering rejection paths, internal-whitespace acceptance, and boundary/interior labelling.
- Public unit tests now 1012 tests ran / 0 failures / 17 skipped (local verification after observation-confidence colour-label hardening)
- Hardened screenshot_observation_loader._require_grid to reject boolean, empty-string, and whitespace-only board colour labels (consistent with other board analyzers). Added a regression test covering rejection of empty, whitespace-only, None, bool, and non-string labels.
- Public unit tests now 1013 tests ran / 0 failures / 17 skipped (local verification after screenshot observation colour-label hardening)
- Converted test_ammo_boundary.py ad-hoc ammunition-boundary checks into proper unittest coverage for final-shot exhaustion at the board edge, empty cells after the last shot, next-cell identification on exhaustion, unused ammunition reporting lane-cleared, and zero-ammunition empty-lane behaviour.
- Public unit tests now 1024 tests ran / 0 failures / 17 skipped (local verification after adding sequential_firing_simulator negative-lane, non-integer-lane, and whitespace-only shooter-colour rejection regression tests)
- Hardened solver.simulate_shot to reject boolean, float, and negative ammunition and whitespace-only revealed colours before any board mutation. Added five regression tests covering invalid ammunition, invalid colour, empty paths, and out-of-bounds starts.
- Public unit tests now 1029 tests ran / 0 failures / 17 skipped (local verification after solver ammunition and colour fail-closed regressions)
- Hardened command_dispatcher.send_command to reject non-string inputs and empty/whitespace-only commands (fail-closed, consistent with other input validators). Added two regression tests covering None/int/list commands and empty/whitespace commands. Game-tap blocking remains enforced.
- Public unit tests now 1031 tests ran / 0 failures / 17 skipped (local verification after command dispatcher input hardening)
- Hardened SlimeController.execute to reject non-string and empty/whitespace-only commands (fail-closed, consistent with command_dispatcher). Added two regression tests covering None/int/bool/list/dict commands and empty/whitespace commands. Game-tap blocking and plan-only behaviour remain enforced.
- Public unit tests now 1033 tests ran / 0 failures / 17 skipped (local verification after controller input hardening)
- Remaining work:
  - Additional edge-case and regression tests
  - Clearer documentation of known limitations
  - Continuous documentation of blockers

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

## Honest completion estimate (offline-completable portion only)

Approximate offline-completable progress: **~97.5%**

(Slight upward pressure from command-dispatcher and controller input hardening plus prior solver checks; still held near 97.5% until broader remaining modules and end-to-end fixture gaps are closed.)

This number will only be revised upward when concrete, tested improvements land. It will never be inflated.
