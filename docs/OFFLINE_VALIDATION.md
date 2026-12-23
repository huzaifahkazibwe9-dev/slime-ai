# OFFLINE_VALIDATION.md

This document records the current offline, independently verifiable status of the slime-ai puzzle-solving system on the reliability-offline-hardening-2026-11 branch.

## Verified baseline (2026-12-21)

| Metric | Value |
|--------|-------|
| Failed | 0 |
| Skipped | 17 |
| Command | `python -m unittest discover` |

Verified baseline updated 2026-12-23: Ran 2312 tests, 0 failures, 17 skipped (OK). Latest: additional edge-case regressions for controller (malformed report status, plan exception fail-closed, resume after pause, never enable taps). Previous: evidence_coordinator.audit_transition (fail-closed TypeError/ValueError on malformed boards; pure synthetic unmutated advisory paths with transition_verified=False / tile_removals_verified=False / game_taps_enabled=False). GAME_TAPS_ENABLED remains False.

Previous: Verified baseline updated 2026-12-22: Ran 2283 tests...

Previous: edge_change_guard rejects non-list rows (TypeError) and additional edge-case regressions (fail-closed, unmutated advisory path, board_transition_verified=False / game_taps_enabled=False). GAME_TAPS_ENABLED remains False.

Previous: palette_calibration colour-label hardening (reject empty/whitespace/bool/non-string board labels; accept None). Two new edge-case regressions. GAME_TAPS_ENABLED remains False.

Skipped tests are evidence-gated on private Level 39 / conveyor fixtures that are not in the public repository. They are not counted as passing.

## Safety invariants (verified by tests)

- `GAME_TAPS_ENABLED` remains `False` in all modules and after every advisory chain.
- No module sets `gameplay_verified = True`, `live_execution_allowed = True`, or equivalent on synthetic data.
- Key entry points fail closed with `TypeError` / `ValueError` on malformed inputs before filesystem or side-effect access.
- Source inputs (boards, GameState, observations) are not mutated by advisory functions.

## Synthetic advisory chains
Latest: firing_evaluator.trace_firing_path / evaluate_firing_target now set explicit advisory flags (gameplay_verified=False, game_taps_enabled=False, live_execution_allowed=False, gameplay_actions_performed=False). Added additional edge-case regressions for fail-closed TypeError/ValueError on malformed inputs and pure synthetic unmutated advisory paths (match/blocked/no-target). GAME_TAPS_ENABLED remains False.

Previous: additional edge-case regressions for screenshot_diff pure helpers (board_geometry, cell_sample, colour_difference). Fail-closed TypeError/ValueError on bad image/size, invalid bounds/col/row, and malformed/non-finite colour sequences. Pure synthetic valid path produces expected geometry/sample/difference with no side effects and no verification claims. GAME_TAPS_ENABLED remains False.
Previous: fail-closed TypeError for non-string selected_colour in powerups.describe_power_up_use and additional edge-case regressions for PowerUpInventory / describe_power_up_use (empty/whitespace colour as unobserved; whitespace names unknown; validate rejects non-str keys and bad values; pure synthetic valid path unmutated with no action/verification claims). GAME_TAPS_ENABLED remains False.
Previous:

Latest: fail-closed validation and additional edge-case regressions for learner.Learner.confidence / history (TypeError on non-string rule; ValueError on invalid limit; None allowed as large limit; pure synthetic valid path has no verification claims). GAME_TAPS_ENABLED remains False.
Previous: additional edge-case regressions for bonded_group_simulator.simulate_bonded_group (fail-closed TypeError on non-GameState / bad shooter_id / non-bool consume_state; ValueError on invalid GameState / unknown shooter / incomplete group; pure synthetic valid path leaves source state unmutated with source_state_unchanged=True and all verification/live flags False; GROUP_NOT_SELECTABLE advisory has no verification claims). GAME_TAPS_ENABLED remains False.
Previous: additional edge-case regressions for planner.plan_next_move / available_groups (fail-closed TypeError on non-GameState and non-dict optional reports; invalid GameState content returns None without mutation; pure synthetic valid path leaves source state unmutated with no gameplay_verified / live_execution_allowed claims). GAME_TAPS_ENABLED remains False.
Previous:
Latest: additional edge-case regressions for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule (fail-closed TypeError/ValueError on non-GameState, invalid GameState content, malformed precomputed board_plan; pure synthetic valid path leaves source state unmutated with source_state_unchanged=True, full_level_complete=False, live_level_completion_verified=False, evidence_verified=False, live_execution_allowed=False, gameplay_actions_performed=False, game_taps_enabled=False; no gameplay verification claims). GAME_TAPS_ENABLED remains False.
Previous:
Latest: additional edge-case regressions for multi_batch_planner.simulate_batch_schedule and strengthened fail-closed validation (non-empty string 'id' required). Fail-closed TypeError/ValueError on non-list shooter_records/batches, non-dict items, missing/invalid/empty/whitespace/non-str id, bad storage_occupied, non-bool allow_storage_reactivation, bad config. Pure synthetic valid path leaves source records unmutated with live_execution_allowed=False / gameplay_actions_performed=False / timing_calibrated_to_game=False; no gameplay verification claims. GAME_TAPS_ENABLED remains False.
Previous: additional edge-case regressions for dynamic_multi_batch.simulate_dynamic_multi_batch (fail-closed TypeError/ValueError on non-GameState, invalid GameState content, non-list batches, bad config, non-bool allow_storage_reactivation, non-callable accessibility_resolver; pure synthetic valid path leaves source state unmutated with source_state_unchanged=True, full_level_complete=False, live_level_completion_verified=False, conveyor_timing_calibrated=False, evidence_verified=False, live_execution_allowed=False, gameplay_actions_performed=False, game_taps_enabled=False; no gameplay verification claims).
Previous: additional edge-case regressions for dynamic_board_simulator.inspect_lane / simulate_dynamic_board (fail-closed TypeError/ValueError on non-GameState, bad/empty/whitespace/bool shooter_id, unknown shooter, invalid direction, invalid GameState content, non-positive/non-int/bool max_shots, non-bool consume_state; pure synthetic valid path leaves source state unmutated with source_state_unchanged=True, gameplay_verified=False, live_execution_allowed=False, gameplay_actions_performed=False, game_taps_enabled=False; no gameplay verification claims).
Latest: additional edge-case regressions for sequential_firing_simulator.validate_board / validate_shooter / simulate_sequence (fail-closed TypeError/ValueError on non-list boards, empty/ragged boards, non-list rows, non-string/bool/None/whitespace cells, non-dict shooters, missing required fields, invalid direction/lane/colour/ammo including bool/non-int/negative/whitespace; pure synthetic valid path leaves inputs unmutated with gameplay_actions_performed=False / original_board_unchanged=True; no gameplay verification claims).
Previous: additional edge-case regressions for rgb_transition_audit.audit_rgb (fail-closed TypeError/ValueError on non-dict previous/current, non-numeric/bool threshold, mismatched image_size/grid_size/bounds, missing/non-list/ragged raw_rgb, invalid RGB samples including bool/non-finite/wrong length; pure synthetic valid path leaves inputs unmutated with visual_transition_verified=False / tile_removals_verified=False / game_taps_enabled=False; GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for observation_region_audit.audit_observation / audit_file (fail-closed TypeError/ValueError on malformed grid_size, image_size, bounds, non-list or dimension-mismatched board, missing/inconsistent snapshot identity, colour-count mismatch; pure synthetic valid path leaves inputs unmutated with gameplay_verified=False / colour_truth_verified=False / planning_authorized=False / game_taps_enabled=False; audit_file rejects malformed JSON before write and does not mutate source). Fixed multi_batch_candidate_planner ranking test to use candidate_order key.
Previous:
Latest: additional edge-case regressions for shooter_order_planner.prepare_groups / plan_orders (fail-closed TypeError/ValueError on non-list shooters/board, non-dict shooters, empty/whitespace IDs and group_ids, non-int/bool or non-positive conveyor_capacity, capacity exceeded; pure synthetic valid path leaves inputs unmutated; GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for powerup_planner.evaluate_powerup_candidates / score_powerup_candidates (fail-closed TypeError on non-GameState, non-PowerUpInventory inventory, non-list hidden_board_circles, non-int/bool observed_extra_slots; invalid inventory content remains soft advisory failure; pure synthetic valid path leaves inputs unmutated with game_action_performed=False; GAME_TAPS_ENABLED remains False). Updated existing tests that previously expected soft failure on bad inventory types or non-list hidden circles.
Previous: additional edge-case regressions for decision_planner.plan_next_decision (fail-closed TypeError on non-GameState, non-dict optional reports, non-PowerUpInventory inventory, non-list hidden_board_circles, non-int/bool observed_extra_slots; pure synthetic valid path leaves inputs unmutated with gameplay_verified=False / game_taps_enabled=False / actions_performed=False; GAME_TAPS_ENABLED remains False). Updated existing test that previously expected soft failure on bad inventory types.
Previous: additional edge-case regressions for colour_mapping_auditor.audit (fail-closed TypeError/ValueError on missing board/raw_rgb/grid_size keys, non-list visible_shooters, non-dict shooters, bad/missing color dicts or names/rgb, non-dict mappings, whitespace IDs/names; pure synthetic valid path leaves inputs unmutated with gameplay_verified=False / gameplay_taps_enabled=False; GAME_TAPS_ENABLED remains False). Updated related tests that previously expected KeyError/IndexError.
Previous: additional edge-case regressions for firing_simulator.validate_board / simulate (fail-closed TypeError/ValueError on non-list boards, wrong dimensions, non-list rows, non-string/bool/None/whitespace cells, malformed direction/lane/ammo/colour including whitespace; pure synthetic valid path leaves input unmutated and makes no verification or live-execution claims). Strengthened colour validation to reject whitespace-only strings.
Previous: additional edge-case regressions for conveyor_simulator.select_group / record_shots / reactivate_group (fail-closed TypeError on non-str or empty/whitespace group_id and shooter_id; pure synthetic valid path remains advisory with live_taps_enabled=False / simulation_only=True, GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for board_loader.load_board (fail-closed TypeError on non-str/Path path and confidence_path; TypeError/ValueError on malformed grid_size, board structure/colours, occupancy mask, and confidence report; pure synthetic valid path leaves source files unmutated with game_taps_enabled=False / verified=False / tile_removals_verified=False / board_transition_verified=False, and GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for resource_manager.ResourceManager.set_mode and can_process (empty string and whitespace-only mode names raise ValueError as unknown operating mode; empty/whitespace/unknown tasks return False without changing mode; game_taps_enabled, background_loop and timer_running remain False).
Previous: additional edge-case regressions for accessibility_auditor.audit_accessibility (fail-closed TypeError on non-GameState / non-dict observations; None accepted as empty; empty shooters yields empty results; bool/non-True tappable treated as unverified; pure synthetic advisory only with inputs unmutated, evidence_verified=False / live_execution_allowed=False / game_taps_enabled=False, GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for region_lane_mapper.map_lane_regions (fail-closed TypeError on non-list board / non-dict graph / non-dict reachability / non-list confidence; ValueError on empty/non-rectangular board, missing or mismatched region grid or confidence dimensions, invalid cell coordinates; pure synthetic advisory only with inputs unmutated, gameplay_verified=False / game_taps_enabled=False, GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for color_topology.analyze_board (fail-closed TypeError on non-list board / non-list first row / non-string or bool/None colour labels; ValueError on empty board, empty rows, non-rectangular boards, subsequent non-list rows, empty/whitespace labels; pure synthetic advisory only with inputs unmutated, gameplay_verified=False / pixel_removal_verified=False / game_taps_enabled=False, GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for region_graph.build_region_graph (fail-closed TypeError on non-list board / non-list rows / non-string or bool colour labels; ValueError on empty board, empty rows, non-rectangular boards, empty/whitespace labels; all-None board accepted; pure synthetic advisory only with inputs unmutated, gameplay_verified=False / game_taps_enabled=False, GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for identity_tracker.validate_observations (fail-closed TypeError on non-list observations and non-dict items; bool/non-True verified rejected; non-string IDs treated as unknown; pure synthetic advisory only with inputs unmutated and GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for planning_gate.evaluate_planning (fail-closed TypeError on non-dict report/candidate; bool ammo unavailable; structure errors block eligibility; pure synthetic advisory only with game_taps_enabled=False / gameplay_verified=False; inputs not mutated; GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for annotation_validator.validate_annotation (fail-closed on bool ammo and slot_index, non-string/empty bonded_ids elements; valid pure synthetic path accepted, inputs not mutated, GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for conveyor_consistency_auditor.build_consistency_report (fail-closed TypeError on non-dict timeline/original, non-string/empty keys, non-dict observations, non-list snapshots; bool/negative ammo invalid without crash; valid synthetic advisory only with gameplay_taps_enabled=False / identity_verified=False; inputs not mutated).
Earlier: restored `confidence_verification_enabled: False` in reachability_confidence.annotate_report so existing advisory-chain assertions succeed; prior edge-case regressions for annotate_report / confidence_status / observation_confidence remain (fail-closed on empty/ragged/non-list matrix rows, dimension mismatch; bool lane coordinates treated as unknown; confidence matrix not mutated; planning eligibility never upgraded by confidence alone; GAME_TAPS_ENABLED remains False).

## How to re-verify

```bash
python -m unittest discover
```

All tests are offline and use only synthetic or public fixtures.

Verified baseline updated 2026-12-23: Ran 2312 tests, 0 failures, 17 skipped (OK). Latest: additional edge-case regressions for controller (malformed report status, plan exception fail-closed, resume after pause, never enable taps). Previous: evidence_coordinator.audit_transition (fail-closed TypeError/ValueError on malformed boards; pure synthetic unmutated advisory paths with transition_verified=False / tile_removals_verified=False / game_taps_enabled=False). GAME_TAPS_ENABLED remains False.

Previous: Verified baseline updated 2026-12-22: Ran 2283 tests...

Previous: edge_change_guard rejects non-list rows (TypeError) and additional edge-case regressions (fail-closed, unmutated advisory path, board_transition_verified=False / game_taps_enabled=False). GAME_TAPS_ENABLED remains False.

Previous: palette_calibration colour-label hardening (reject empty/whitespace/bool/non-string board labels; accept None). Two new edge-case regressions. GAME_TAPS_ENABLED remains False.
