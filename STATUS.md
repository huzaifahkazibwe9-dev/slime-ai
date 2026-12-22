# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-22

## Current offline verification baseline

- Full unit suite: **Ran 2230 tests, 0 failures, 17 skipped** (python -m unittest discover; OK)
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
Added additional edge-case regressions for persistent_transition.persistent_transition. Fail-closed TypeError/ValueError on non-dict observations, mismatched image_size/grid_size/bounds, invalid grid/image/bounds (bool, non-positive, wrong length, non-finite), bad thresholds (bool/negative/non-finite/non-numeric), malformed/missing/ragged/invalid RGB grids and samples. Pure synthetic valid path leaves inputs unmutated with persistent_changes_are_candidates_only=True, tile_removals_verified=False, board_transition_verified=False, game_taps_enabled=False; no verification claims. GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:
Added additional edge-case regressions for snapshot_sync.synchronise_audit, synchronise_bundle, validate_capture_freshness and _parse_aware_timestamp. Fail-closed TypeError/ValueError on non-dict board/observations, non-string non-None timestamps, invalid/naive/empty timestamps, bad now datetime, and non-finite/negative thresholds. Pure synthetic valid path confirms synchronised=True with game_taps_enabled=False, warning present, and inputs unmutated. No verification claims. GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:
Strengthened identity_tracker.validate_observations to fail-closed TypeError/ValueError on non-str or empty/whitespace frame_id, position_id, and shooter_id. Updated existing and additional edge-case regressions. Pure synthetic valid path leaves inputs unmutated with no verification claims. GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:
Strengthened accessibility_utils.normalize_accessible_ids to fail-closed on bool items, non-str/non-int items, and empty/whitespace string IDs (in addition to existing container rejections). Added additional edge-case regressions. Pure synthetic valid path produces a set of string IDs with no side effects and no verification claims. GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:
Added additional edge-case regressions for screenshot_diff pure helpers (board_geometry, cell_sample, colour_difference). Fail-closed TypeError/ValueError on bad image/size, invalid bounds/col/row, and malformed/non-finite colour sequences. Pure synthetic valid path produces expected geometry/sample/difference with no side effects and no verification claims. GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:
Added additional edge-case regressions for color_matcher.build_color_match_report and rgb_distance. Fail-closed TypeError/ValueError on non-dict board_data/shooter_data, bad/non-finite/negative threshold, malformed raw_rgb (non-list, empty, non-list/ragged/non-rectangular rows, invalid RGB samples including bool/non-finite/wrong length), malformed visible_shooters (non-list, non-dict items, missing/invalid color dict, bad rgb/name/id/ammo). Pure synthetic valid path leaves inputs unmutated with confirmed_targets=False, gameplay_colour_mapping_verified=False, game_taps_enabled=False; no verification claims. GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:
Added fail-closed TypeError for non-string selected_colour in powerups.describe_power_up_use and additional edge-case regressions for PowerUpInventory / describe_power_up_use. Empty/whitespace selected_colour treated as TARGET_COLOUR_UNOBSERVED; whitespace/empty names treated as UNKNOWN_POWER_UP; validate rejects non-str keys and bad numeric values (bool/float/negative). Pure synthetic valid path leaves inventory unmutated with purchase_performed=False / game_action_performed=False and no verification claims; GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:

Added fail-closed validation and additional edge-case regressions for learner.Learner.confidence and history. TypeError on non-string rule for confidence; ValueError on non-positive-int / bool / non-int limit for history (None treated as effectively unlimited). Pure synthetic valid path records/computes without verification claims; GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:
Added additional edge-case regressions for bonded_group_simulator.simulate_bonded_group. Fail-closed TypeError on non-GameState, bad/empty/whitespace/bool/non-str shooter_id, and non-bool consume_state. ValueError on invalid GameState content (empty/ragged boards), unknown shooter, and incomplete bonded groups (caught by state validation). Pure synthetic valid path leaves source state unmutated with source_state_unchanged=True, gameplay_verified=False, evidence_verified=False, live_execution_allowed=False, gameplay_actions_performed=False, game_taps_enabled=False. GROUP_NOT_SELECTABLE advisory report also has no verification claims and leaves source unchanged. No private fixtures. Offline/advisory only.

Previous:
Added additional edge-case regressions for planner.plan_next_move and available_groups. Fail-closed TypeError on non-GameState and non-dict optional reports; invalid GameState content returns None without mutation. Pure synthetic valid path leaves source state unmutated, makes no gameplay_verified / live_execution_allowed claims, and GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only.

Previous:
Added additional edge-case regressions for GameState select_group, transfer_from_storage, validate, can_add_to_conveyor and LifeState non-finite timestamps. Fail-closed returns False or reports errors on unknown/inaccessible shooters, full conveyor, empty/ragged boards, invalid colour labels, asymmetric bonds, oversized bonded groups, non-positive conveyor counts, and non-finite timestamps (state unchanged). Pure synthetic valid path mutates only as expected for select_group (accessible disabled, added to conveyor). No gameplay verification claims. GAME_TAPS_ENABLED remains False.

Previous:
Added additional edge-case regressions for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule. Fail-closed TypeError/ValueError on non-GameState, invalid GameState content (empty/ragged boards), malformed precomputed board_plan (non-dict, non-list sequence, empty/whitespace group_id, non-dict sequence items). Pure synthetic valid path leaves source state unmutated with source_state_unchanged=True, full_level_complete=False, live_level_completion_verified=False, evidence_verified=False, live_execution_allowed=False, gameplay_actions_performed=False, game_taps_enabled=False; no gameplay verification claims. GAME_TAPS_ENABLED remains False.

Previous:
Added additional edge-case regressions for multi_batch_planner.simulate_batch_schedule and strengthened fail-closed validation (non-empty string 'id' required on each shooter record). Fail-closed TypeError/ValueError on non-list shooter_records/batches, non-dict items, missing/invalid/empty/whitespace/non-str id, bad storage_occupied (non-int/bool/negative), non-bool allow_storage_reactivation, bad config. Pure synthetic valid path leaves source records unmutated with live_execution_allowed=False, gameplay_actions_performed=False, timing_calibrated_to_game=False; no gameplay verification claims. GAME_TAPS_ENABLED remains False.

Previous: Added additional edge-case regressions for dynamic_multi_batch.simulate_dynamic_multi_batch (fail-closed TypeError/ValueError on non-GameState, invalid GameState content, non-list batches, bad config, non-bool allow_storage_reactivation, non-callable accessibility_resolver; pure synthetic valid path leaves source state unmutated with source_state_unchanged=True, full_level_complete=False, live_level_completion_verified=False, conveyor_timing_calibrated=False, evidence_verified=False, live_execution_allowed=False, gameplay_actions_performed=False, game_taps_enabled=False; no gameplay verification claims).

Previous: Added additional edge-case regressions for dynamic_board_simulator.inspect_lane / simulate_dynamic_board (fail-closed TypeError/ValueError on non-GameState, bad/empty/whitespace/bool shooter_id, unknown shooter, invalid direction, invalid GameState content, non-positive/non-int/bool max_shots, non-bool consume_state; pure synthetic valid path leaves source state unmutated with source_state_unchanged=True, gameplay_verified=False, live_execution_allowed=False, gameplay_actions_performed=False, game_taps_enabled=False; no gameplay verification claims).

Previous: Added additional edge-case regressions for sequential_firing_simulator.validate_board / validate_shooter / simulate_sequence (fail-closed TypeError/ValueError on non-list boards, empty/ragged boards, non-list rows, non-string/bool/None/whitespace cells, non-dict shooters, missing required fields, invalid direction/lane/colour/ammo including bool/non-int/negative/whitespace; pure synthetic valid path leaves inputs unmutated with gameplay_actions_performed=False / original_board_unchanged=True; no gameplay verification claims).

Previous: Added additional edge-case regressions for rgb_transition_audit.audit_rgb (fail-closed TypeError/ValueError on non-dict previous/current, non-numeric/bool threshold, mismatched image_size/grid_size/bounds, missing/non-list/ragged raw_rgb, invalid RGB samples including bool/non-finite/wrong length; pure synthetic valid path leaves inputs unmutated with visual_transition_verified=False / tile_removals_verified=False / game_taps_enabled=False; GAME_TAPS_ENABLED remains False).

Previous: Added additional edge-case regressions for observation_region_audit.audit_observation / audit_file (fail-closed TypeError/ValueError on malformed grid_size, image_size, bounds, non-list or dimension-mismatched board, missing/inconsistent snapshot identity, colour-count mismatch; pure synthetic valid path leaves inputs unmutated with gameplay_verified=False / colour_truth_verified=False / planning_authorized=False / game_taps_enabled=False; audit_file rejects malformed JSON before write and does not mutate source). Fixed multi_batch_candidate_planner ranking test to use candidate_order key.

Previous: Added additional edge-case regressions for observation_pipeline.evaluate_observations (fail-closed TypeError on non-dict observations; malformed boards rejected as REJECTED_INCOMPATIBLE_OBSERVATIONS or REJECTED_INVALID_BOARD without raising; pure synthetic valid path leaves inputs unmutated with transition_verified=False / tile_removals_verified=False / game_taps_enabled=False; GAME_TAPS_ENABLED remains False).

## Remaining offline work

- Additional edge-case regressions for remaining advisory modules (ongoing).
- Broader end-to-end fixture coverage (blocked on private Level 39 evidence).

## Blocked (requires external evidence)

- Android / Termux device validation with real screenshots and timings.
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels.
- Live-game conveyor timing and tile-removal semantics verification.

Offline/advisory scope only. No gameplay taps, automation, or purchases enabled. No device results or human labels fabricated.
