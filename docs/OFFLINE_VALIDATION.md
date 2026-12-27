# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-27, after multi_batch_planner explicit flags)

- Full unit suite: 2696 tests, 0 failures, 17 skipped.
- Latest additions: explicit fail-closed safety flags (`gameplay_verified: False` and `game_taps_enabled: False` in addition to existing `live_execution_allowed: False`, `gameplay_actions_performed: False`) on multi_batch_planner.simulate_batch_schedule (both early-reject and final paths). Existing multi-batch unit, advisory-chain, readiness-occupancy, edge-case, and longest-chain tests now require the explicit False flags. Previous: evolving_board_planner, capacity_aware_evolving_planner. Pure in-memory only. GAME_TAPS_ENABLED remains False.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.
- All advisory and diagnostic paths keep GAME_TAPS_ENABLED = False, gameplay_verified = False, and live_execution_allowed = False.
- Synthetic edge-case regressions cover fail-closed TypeError/ValueError behaviour across dozens of modules.

## Scope

Offline structural integrity, fail-closed input validation, and advisory simulation only.  
Does not establish live-game colour accuracy, conveyor mechanics, shooter identity, or Android/Termux readiness.

## Blockers

- Private evidence fixtures for Level 39 and conveyor observations.
- Human-reviewed labels for shooter identity, colour, ammunition, and bonded groups.
- Device-side screenshots, timings, and failure modes.
