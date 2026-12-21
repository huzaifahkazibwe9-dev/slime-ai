# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-21

## Current offline verification baseline

- Full unit suite: **2116 tests collected, 2099 passed, 0 failures, 17 skipped** (python -m unittest discover)
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
Added additional edge-case regressions for observation_pipeline.evaluate_observations (fail-closed TypeError on non-dict observations; malformed boards rejected as REJECTED_INCOMPATIBLE_OBSERVATIONS or REJECTED_INVALID_BOARD without raising; pure synthetic valid path leaves inputs unmutated with transition_verified=False / tile_removals_verified=False / game_taps_enabled=False; GAME_TAPS_ENABLED remains False).

Previous: Added additional edge-case regressions for shooter_order_planner.prepare_groups / plan_orders (fail-closed TypeError/ValueError on non-list shooters/board, non-dict shooters, empty/whitespace IDs and group_ids, non-int/bool or non-positive conveyor_capacity, capacity exceeded; pure synthetic valid path leaves inputs unmutated; GAME_TAPS_ENABLED remains False).

Previous: Added additional edge-case regressions for multi_batch_candidate_planner.plan_multi_batch_candidates and strengthened fail-closed validation (TypeError on non-GameState, non-int/bool max_candidates, and non-SimulatorConfig config; ValueError on non-positive max_candidates and invalid GameState; pure synthetic valid path leaves inputs unmutated with evidence_verified=False / live_execution_allowed=False / gameplay_actions_performed=False / game_taps_enabled=False). Updated existing advisory-chain and synthetic-pipeline tests that previously expected ValueError for bool/string max_candidates.

Previous: Added additional edge-case regressions for powerup_planner.evaluate_powerup_candidates / score_powerup_candidates and strengthened fail-closed validation (TypeError on non-GameState, non-PowerUpInventory inventory, non-list hidden_board_circles, non-int/bool observed_extra_slots; invalid inventory content remains soft advisory failure; pure synthetic valid path leaves inputs unmutated with game_action_performed=False). Updated existing tests that previously expected soft failure on bad inventory types or non-list hidden circles.

## Remaining offline work

- Additional edge-case regressions for remaining advisory modules (ongoing).
- Broader end-to-end fixture coverage (blocked on private Level 39 evidence).

## Blocked (requires external evidence)

- Android / Termux device validation with real screenshots and timings.
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels.
- Live-game conveyor timing and tile-removal semantics verification.

Offline/advisory scope only. No gameplay taps, automation, or purchases enabled. No device results or human labels fabricated.
