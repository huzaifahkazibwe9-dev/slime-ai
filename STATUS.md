Last updated: 2026-12-15 (reliability-offline-hardening-2026-11; add synthetic occupancy_mask advisory-chain edge regressions; verified 1599-test baseline, 0 failures, 17 skipped)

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

- Latest: Extended synthetic offline end-to-end pipeline regressions for occupancy_mask.build_occupancy_mask. Confirms provisional occupancy (verified=False), fail-closed on malformed nested/non-string/whitespace cells, single-cell/all-None/large-board edges, source not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1599 tests.

## 4. Reliability
- Latest: Extended synthetic offline end-to-end pipeline regressions for firing_observation.validate_observation. Confirms advisory (False, msg) results for semantic rejections (unknown position, wrong direction/lane, no ammo decrease, out-of-board, unconfirmed, malformed cell, non-int coordinates) without claiming consistency/verification; additional fail-closed TypeError on whitespace position_id and bool ammo; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, source board not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1595 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for region_detector.find_connected_regions (pure function extracted from private-fixture script). Confirms advisory region list with no verified/gameplay flags claimed, fail-closed TypeError/ValueError on non-list/empty/non-rectangular/non-string-cell boards, background-only yields empty, source board not mutated; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1591 tests.
- Latest: Extended synthetic offline end-to-end pipeline regressions for orchestration.run_evolving_board_diagnostic and run_capacity_aware_evolving_diagnostic. Confirms advisory reports with evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remaining False, full_level_complete False; fail-closed TypeError on non-GameState; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, source state not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1593 tests.


- Latest: Extended synthetic offline end-to-end pipeline regressions for learner.Learner (advisory success/confidence results with no gameplay_verified or game_taps_enabled claimed; fail-closed TypeError/ValueError on non-string inputs and invalid source; advisory chain to occupancy_mask on pure temporary synthetic data confirming occupancy provisional, source inputs not mutated, GAME_TAPS_ENABLED remains False). Uses only temporary synthetic DB via path patch. No private fixtures. Offline/advisory only. Updates baseline to 1590 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for stable_core_auditor pure functions (audit_pair and sha256). Confirms advisory pair results with no planning_authorized or game_taps_enabled claimed by the pure function, fail-closed TypeError on non-path inputs to sha256, identical boards produce zero core changes, mutated boards detect changes, source arrays not mutated; advisory chain to occupancy_mask on pure temporary synthetic data confirming occupancy provisional, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1589 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for capture_pipeline.load_capture_config (advisory config dict with no gameplay_verified/game_taps_enabled/evidence_verified claimed; fail-closed TypeError/ValueError on non-path inputs, non-object JSON, malformed panel_bounds (bool/float/wrong length), missing/invalid capture_session_id, missing/naive captured_at; run_capture_pipeline type checks before any subprocess; advisory chain to occupancy_mask on pure temporary synthetic JSON confirming occupancy provisional, source config not mutated, GAME_TAPS_ENABLED remains False). No private fixtures. Offline/advisory only. Updates baseline to 1588 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for shooter_detector pure functions (validate_panel_image_size, assess_color_sample, identify_color). Confirms advisory quality flags only (DISTINCT_SAMPLE / LOW_CONFIDENCE_SAMPLE, colour name), no identity/colour/gameplay verification claimed, fail-closed TypeError/ValueError on non-integer dimensions/coordinates, wrong aspect ratio, edge samples; advisory chain to occupancy_mask on pure temporary synthetic images and RGB values confirming occupancy provisional, source image not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1587 tests.

- Latest: Added additional edge-case regressions for ammo_reconciliation (bool/float rejection, zero counts, overshoot clamping, missing provenance, mismatched position_id, whitespace ID fail-closed, negative ammo stored as None). Confirms verified remains False without explicit confirmation, reconciliation never claims consistency on invalid counts, occupancy chain stays provisional, inputs not mutated, GAME_TAPS_ENABLED remains False. Pure in-memory synthetic data. Updates baseline to 1587 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for calibrate_shooter_panel.create_preview (advisory metadata result with no game_taps_enabled/gameplay_verified/evidence_verified claimed; fail-closed TypeError/ValueError on non-path inputs, invalid step/max_width; advisory chain to occupancy_mask on pure temporary synthetic images confirming occupancy provisional, source image not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic PNG images. Updates baseline to 1585 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for screenshot_diff.compare (advisory result with actual_firing_verified and gameplay_access_enabled remaining False; fail-closed TypeError/ValueError on non-path inputs and mismatched image sizes; advisory chain to occupancy_mask on pure temporary synthetic images confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic PNG images. Updates baseline to 1584 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for level_loader.load_level (screenshot observation mode) (advisory GameState and audit with all verification/taps flags remaining False, colour_truth_verified/vision_occupancy_verified/board_transition_verified/shooter_positions_gameplay_verified/initial_occupancy_confirmed remaining False; fail-closed TypeError/ValueError on non-int level, non-path observation/shooter paths, malformed observation payloads; advisory chain to occupancy_mask on pure temporary synthetic JSON confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for board_loader.load_board (advisory result with game_taps_enabled, verified, tile_removals_verified, board_transition_verified remaining False; fail-closed TypeError/ValueError on non-path inputs and malformed vision payloads; advisory chain to occupancy_mask on pure temporary synthetic JSON confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for dynamic_board_simulator.simulate_dynamic_board (advisory report with gameplay_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remaining False, source_state_unchanged True; fail-closed TypeError/ValueError on non-GameState, invalid shooter_id, unknown shooter, non-positive/bool max_shots, non-bool consume_state; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for screenshot_observation_loader.load_observed_level (advisory GameState and audit with all verification/taps flags remaining False, colour_truth_verified/vision_occupancy_verified/board_transition_verified/shooter_positions_gameplay_verified/initial_occupancy_confirmed remaining False; fail-closed TypeError/ValueError on non-int level, non-path observation/shooter paths, malformed observation payloads; advisory chain to occupancy_mask on pure temporary synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for resource_manager.ResourceManager (advisory status with game_taps_enabled remaining False, PLAY mode blocked by PermissionError, no gameplay flags claimed; fail-closed TypeError/ValueError on non-string mode/task and unknown mode; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for shooter_loader.load_shooters (advisory Shooter objects with accessible remaining False, no gameplay flags claimed; fail-closed TypeError/ValueError on non-path inputs and malformed detection payloads including non-list shooters, invalid IDs/colours, undersized bonded groups; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for accessibility_utils.normalize_accessible_ids (advisory ID set with no gameplay flags claimed; fail-closed TypeError on string/bytes/dict/non-iterable observed; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Hardened `firing_integration_test.py` so unittest discovery no longer fails when private `data/vision_level39.json` is absent. Module-level fixture load moved behind `@unittest.skipUnless`; Level 39 adapter↔simulator agreement remains evidence-gated. Public/offline checkout: 1568 tests, 0 failures, 17 skipped. No private fixtures fabricated. Offline/advisory only. No gameplay taps enabled.

- Latest: Extended synthetic offline end-to-end pipeline regressions for geometry_adapter.apply_geometry (advisory geometry result with accessible remaining False, no gameplay access granted; fail-closed TypeError/ValueError on non-Shooter, non-string segment, unknown segment, non-pair screen_center/image_size, bool components, position_verified not exactly True; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for firing_adapter.evaluate_lane_target (advisory result with no gameplay_actions_performed/game_taps_enabled/evidence_verified claimed, source inputs not mutated; fail-closed TypeError/ValueError on non-GameState, non-string direction, unsupported direction, non-int/bool lane, out-of-range lane, invalid shooter_colour; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for orchestration.run_multi_batch_diagnostic (advisory report with evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remaining false, source_state_unchanged True; fail-closed TypeError on non-GameState; invalid max_candidates captured as diagnostic error status; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for execution_engine.run_dry_simulation (advisory report with evidence_verified/live_execution_allowed/gameplay_actions_performed remaining false, source_state_unchanged True; fail-closed TypeError/ValueError on non-GameState, non-positive max_candidates, bool max_candidates; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for controller.SlimeController (advisory status with tap_enabled, gameplay_ready, touch_injection and gameplay_actions_performed remaining false; fail-closed on non-string/empty/unknown commands and TAP; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

(Truncated for brevity in this update; full prior history remains in previous commits. See git log for complete reliability notes.)

## 5. Documentation
- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the verified test baseline
- Safety invariants (no gameplay taps, no fabricated device results) documented and enforced in tests

## Honest blockers (require human / device evidence)
1. Real Android device screenshots, timings, and failure modes under Termux
2. Human-reviewed ground-truth labels for shooters, colours, ammunition, bonded groups
3. Private Level 39 / conveyor fixtures for the 17 currently skipped evidence-gated tests
4. Live-game conveyor timing and tile-removal semantics (cannot be fully validated offline)
