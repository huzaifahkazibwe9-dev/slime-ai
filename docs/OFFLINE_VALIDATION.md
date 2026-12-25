# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-25)

- Full unit suite: 2549 tests, 0 failures, 17 skipped.
- Latest additions: synthetic vision→…→capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule → decision_planner.plan_next_decision (structural ordinary-move + power-up advice on synthetic incomplete GameState, source state unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
