# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-26)

- Full unit suite: 2612 tests, 0 failures, 17 skipped.
- Latest additions: synthetic capacity_aware_evolving_planner → decision_planner.plan_next_decision → resource_manager.ResourceManager → firing_evaluator.evaluate_firing_target → firing_simulator.simulate → sequential_firing_simulator.simulate_sequence → bonded_group_simulator.simulate_bonded_group (bonded-group dry-run on synthetic GameState after sequential simulation; source state unchanged; all gameplay flags remain False). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic capacity_aware_evolving_planner → decision_planner.plan_next_decision → resource_manager.ResourceManager → firing_evaluator.evaluate_firing_target → firing_simulator.simulate → sequential_firing_simulator.simulate_sequence (sequential multi-shooter simulation on synthetic board after pure firing; gameplay_actions_performed remains False). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic capacity_aware_evolving_planner → decision_planner.plan_next_decision → resource_manager.ResourceManager (mode/can_process checks after decision; ANALYSE permitted, PLAY blocked; all gameplay flags remain False). Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
