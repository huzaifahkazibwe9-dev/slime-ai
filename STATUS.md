# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-21

## Current offline verification baseline

- Full unit suite: **2116 tests collected, 2099 passed, 0 failures, 17 skipped** (python -m unittest discover)
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
Added additional edge-case regressions for shooter_order_planner.prepare_groups / plan_orders (fail-closed TypeError/ValueError on non-list shooters/board, non-dict shooters, empty/whitespace IDs and group_ids, non-int/bool or non-positive conveyor_capacity, capacity exceeded; pure synthetic valid path leaves inputs unmutated; GAME_TAPS_ENABLED remains False).

Previous: Added additional edge-case regressions for multi_batch_candidate_planner.plan_multi_batch_candidates and strengthened fail-closed validation (TypeError on non-GameState, non-int/bool max_candidates, and non-SimulatorConfig config; ValueError on non-positive max_candidates and invalid GameState; pure synthetic valid path leaves inputs unmutated with evidence_verified=False / live_execution_allowed=False / gameplay_actions_performed=False / game_taps_enabled=False). Updated existing advisory-chain and synthetic-pipeline tests that previously expected ValueError for bool/string max_candidates.

Previous: Added additional edge-case regressions for powerup_planner.evaluate_powerup_candidates / score_powerup_candidates and strengthened fail-closed validation (TypeError on non-GameState, non-PowerUpInventory inventory, non-list hidden_board_circles, non-int/bool observed_extra_slots; invalid inventory content remains soft advisory failure; pure synthetic valid path leaves inputs unmutated with game_action_performed=False). Updated existing tests that previously expected soft failure on bad inventory types or non-list hidden circles.

Previous: Added additional edge-case regressions for decision_planner.plan_next_decision and strengthened fail-closed validation (TypeError on non-GameState, non-dict optional reports, non-PowerUpInventory inventory, non-list hidden_board_circles, non-int/bool observed_extra_slots; pure synthetic valid path leaves inputs unmutated with gameplay_verified=False / game_taps_enabled=False / actions_performed=False). Updated existing test that previously expected soft failure on bad inventory types.

Previous: Added additional edge-case regressions for colour_mapping_auditor.audit and strengthened fail-closed validation (TypeError/ValueError on missing board keys, non-list visible_shooters, non-dict shooters, bad/missing color dicts or names/rgb, non-dict mappings, whitespace IDs/names; pure synthetic valid path leaves inputs unmutated with gameplay_verified=False / gameplay_taps_enabled=False). Updated related tests that previously expected KeyError/IndexError.

Previous: Added edge-case regressions for firing_simulator.validate_board / simulate (fail-closed TypeError/ValueError on non-list boards, wrong dimensions, non-list rows, non-string/bool/None/whitespace cells, malformed direction/lane/ammo/colour including whitespace colour; pure synthetic valid path leaves input board unmutated and makes no verification or live-execution claims). Strengthened colour check to reject whitespace-only strings.

Previous: Added edge-case regressions for conveyor_simulator.select_group / record_shots / reactivate_group (fail-closed TypeError on non-str or empty/whitespace group_id and shooter_id; pure synthetic valid path remains advisory with live_taps_enabled=False / simulation_only=True, GAME_TAPS_ENABLED remains False).

Previous: Added edge-case regressions for board_loader.load_board (fail-closed TypeError on non-str/Path path and confidence_path; TypeError/ValueError on malformed grid_size, board structure/colours, occupancy mask, and confidence report; pure synthetic valid path leaves source files unmutated with game_taps_enabled=False / verified=False / tile_removals_verified=False / board_transition_verified=False, and GAME_TAPS_ENABLED remains False).

Previous: edge-case regressions for resource_manager.ResourceManager.set_mode and can_process (empty string and whitespace-only mode names raise ValueError as unknown operating mode; empty/whitespace/unknown tasks return False without changing mode; game_taps_enabled, background_loop and timer_running remain False).

## Remaining offline work

- Additional edge-case regressions for remaining advisory modules (ongoing).
- Broader end-to-end fixture coverage (blocked on private Level 39 evidence).

## Blocked (requires external evidence)

- Android / Termux device validation with real screenshots and timings.
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels.
- Live-game conveyor timing and tile-removal semantics verification.

Offline/advisory scope only. No gameplay taps, automation, or purchases enabled. No device results or human labels fabricated.
