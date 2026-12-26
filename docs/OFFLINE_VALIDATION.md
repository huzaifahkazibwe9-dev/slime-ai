# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-26)

- Full unit suite: 2599 tests, 0 failures, 17 skipped.
- Latest additions: synthetic vision→…→edge_change_guard.inspect_edge_changes → readiness_coordinator.assess → ammo_reconciliation.validate_ammo_observation / reconcile_simulated_ammo → planning_gate.evaluate_planning → decision_planner.plan_next_decision (decision planning on synthetic incomplete GameState after planning gate; ordinary_move_evidence_gated=True; all gameplay flags remain False). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic vision→…→edge_change_guard.inspect_edge_changes → readiness_coordinator.assess (readiness assessment on synthetic incomplete GameState; all verification and action flags remain false). Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
