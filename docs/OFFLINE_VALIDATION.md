# Offline Validation Guide

This document describes the supported offline validation path for Slime AI.
It does **not** claim device validation or gameplay verification.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt` (`Pillow`, `numpy`)
- No live game interaction is performed by any command below

## Quick offline checks

```bash
# Syntax check of deployment scripts
bash -n build_pipeline.sh deploy_termux.sh

# Compile all Python modules
python -m compileall -q .

# Full unit suite (expected: 0 failures; some tests skipped without private fixtures)
python -m unittest discover
```

## Current verified baseline
- Latest: Extended synthetic offline end-to-end pipeline regressions for occupancy_mask.build_occupancy_mask. Confirms provisional occupancy result (verified remains False), fail-closed TypeError/ValueError on nested non-lists, non-string cells (list/dict/bool/float), whitespace variants; single-cell and all-None edges; large synthetic board; source board not mutated; GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1599 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for firing_observation.validate_observation. Confirms advisory (False, msg) results for semantic rejections (unknown position, wrong direction/lane, no ammo decrease, out-of-board, unconfirmed, malformed cell, non-int coordinates) without claiming consistency/verification; additional fail-closed TypeError on whitespace position_id and bool ammo; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, source board not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1595 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for orchestration.run_evolving_board_diagnostic and run_capacity_aware_evolving_diagnostic. Confirms advisory reports with evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remaining False, full_level_complete False; fail-closed TypeError on non-GameState; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, source state not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1593 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for region_detector.find_connected_regions (pure function extracted from private-fixture script). Confirms advisory region list with no verified/gameplay flags claimed, fail-closed TypeError/ValueError on non-list/empty/non-rectangular/non-string-cell boards, background-only yields empty, source board not mutated; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1593 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for stable_core_auditor pure functions (audit_pair and sha256). Confirms advisory pair results with no planning_authorized or game_taps_enabled claimed by the pure function, fail-closed TypeError on non-path inputs to sha256, identical boards produce zero core changes, mutated boards detect changes, source arrays not mutated; advisory chain to occupancy_mask on pure temporary synthetic data confirming occupancy provisional, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1593 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for learner.Learner (advisory success/confidence results with no gameplay_verified or game_taps_enabled claimed; fail-closed TypeError/ValueError on non-string inputs and invalid source; advisory chain to occupancy_mask on pure temporary synthetic data confirming occupancy provisional, source inputs not mutated, GAME_TAPS_ENABLED remains False). Uses only temporary synthetic DB via path patch. No private fixtures. Offline/advisory only. Updates baseline to 1593 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for capture_pipeline.load_capture_config (advisory config dict with no gameplay_verified/game_taps_enabled/evidence_verified claimed; fail-closed TypeError/ValueError on non-path inputs, non-object JSON, malformed panel_bounds (bool/float/wrong length), missing/invalid capture_session_id, missing/naive captured_at; run_capture_pipeline type checks before any subprocess; advisory chain to occupancy_mask on pure temporary synthetic JSON confirming occupancy provisional, source config not mutated, GAME_TAPS_ENABLED remains False). No private fixtures. Offline/advisory only. Updates baseline to 1588 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for shooter_detector pure functions (validate_panel_image_size, assess_color_sample, identify_color). Confirms advisory quality flags only (DISTINCT_SAMPLE / LOW_CONFIDENCE_SAMPLE, colour name), no identity/colour/gameplay verification claimed, fail-closed TypeError/ValueError on non-integer dimensions/coordinates, wrong aspect ratio, edge samples; advisory chain to occupancy_mask on pure temporary synthetic images and RGB values confirming occupancy provisional, source image not mutated, GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1587 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for calibrate_shooter_panel.create_preview (advisory metadata result with no game_taps_enabled/gameplay_verified/evidence_verified claimed; fail-closed TypeError/ValueError on non-path inputs, invalid step/max_width; advisory chain to occupancy_mask on pure temporary synthetic images confirming occupancy provisional, source image not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic PNG images. Updates baseline to 1585 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for screenshot_diff.compare (advisory result with actual_firing_verified and gameplay_access_enabled remaining False; fail-closed TypeError/ValueError on non-path inputs and mismatched image sizes; advisory chain to occupancy_mask on pure temporary synthetic images confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic PNG images. Updates baseline to 1584 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for level_loader.load_level (screenshot observation mode) (advisory GameState and audit with all verification/taps flags remaining False, colour_truth_verified/vision_occupancy_verified/board_transition_verified/shooter_positions_gameplay_verified/initial_occupancy_confirmed remaining False; fail-closed TypeError/ValueError on non-int level, non-path observation/shooter paths, malformed observation payloads; advisory chain to occupancy_mask on pure temporary synthetic JSON confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. Updates baseline to 1584 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for board_loader.load_board (advisory result with game_taps_enabled, verified, tile_removals_verified, board_transition_verified remaining False; fail-closed TypeError/ValueError on non-path inputs and malformed vision payloads; advisory chain to occupancy_mask on pure temporary synthetic JSON confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. Updates baseline to 1581 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for dynamic_board_simulator.simulate_dynamic_board (advisory report with gameplay_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled remaining False, source_state_unchanged True; fail-closed TypeError/ValueError on non-GameState, invalid shooter_id, unknown shooter, non-positive/bool max_shots, non-bool consume_state; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Updates baseline to 1579 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for screenshot_observation_loader.load_observed_level (advisory GameState and audit with all verification/taps flags remaining False, colour_truth_verified/vision_occupancy_verified/board_transition_verified/shooter_positions_gameplay_verified/initial_occupancy_confirmed remaining False; fail-closed TypeError/ValueError on non-int level, non-path observation/shooter paths, malformed observation payloads; advisory chain to occupancy_mask on pure temporary synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. Updates baseline to 1578 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for resource_manager.ResourceManager (advisory status with game_taps_enabled remaining False, PLAY mode blocked by PermissionError, no gameplay flags claimed; fail-closed TypeError/ValueError on non-string mode/task and unknown mode; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Updates baseline to 1576 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for shooter_loader.load_shooters (advisory Shooter objects with accessible remaining False, no gameplay flags claimed; fail-closed TypeError/ValueError on non-path inputs and malformed detection payloads including non-list shooters, invalid IDs/colours, undersized bonded groups; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Uses only temporary synthetic JSON. Updates baseline to 1575 tests. No private fixtures. Offline/advisory only.

- Latest: Extended synthetic offline end-to-end pipeline regressions for accessibility_utils.normalize_accessible_ids (advisory ID set with no gameplay flags claimed; fail-closed TypeError on string/bytes/dict/non-iterable observed; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). Updates baseline to 1573 tests. No private fixtures. Offline/advisory only.

- Latest: Added synthetic safety confirmation regression (occupancy_mask and GameState keep taps disabled and occupancy provisional on pure in-memory data; fail-closed on malformed boards). Updates baseline to 1571 tests. No private fixtures. Offline/advisory only.
Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-15):
- Extended synthetic offline end-to-end pipeline regressions for firing_adapter.evaluate_lane_target (advisory result with no gameplay_actions_performed/game_taps_enabled/evidence_verified claimed, source inputs not mutated; fail-closed TypeError/ValueError on non-GameState, non-string direction, unsupported direction, non-int/bool lane, out-of-range lane, invalid shooter_colour; advisory chain to occupancy_mask on pure in-memory synthetic data confirming occupancy provisional, inputs not mutated, no game_taps_enabled or gameplay_verified claimed). No private fixtures. Offline/advisory only.

**1599 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## Safety

- `GAME_TAPS_ENABLED` remains False in all offline paths
- No module claims `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules
