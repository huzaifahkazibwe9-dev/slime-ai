# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-27, after evidence chain extension)

- Full unit suite: 2683 tests, 0 failures, 17 skipped.
- Latest additions: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator → select_group/tick + firing_simulator.simulate → conveyor_simulator.record_shots + sequential_firing_simulator.simulate_sequence → shooter_order_planner.plan_orders → ammo_reconciliation.reconcile_simulated_ammo + validate_ammo_observation → evidence_coordinator.audit_transition (pure evidence-coordinator board-transition audit after ammunition reconciliation; transition_verified and tile_removals_verified remain False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator → select_group/tick + firing_simulator.simulate → conveyor_simulator.record_shots + sequential_firing_simulator.simulate_sequence → shooter_order_planner.plan_orders → ammo_reconciliation.reconcile_simulated_ammo + validate_ammo_observation (pure ammunition conservation reconciliation and incomplete observation validation after shooter-order planning; consistent when math matches; verified remains False without explicit human confirmation; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Note: latest chain test fixed to use shared group_id for atomic select_group and correct sequential_firing_simulator return assertions (no top-level status; uses shooters_simulated/total_shots_used/etc.).
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator → select_group/tick + firing_simulator.simulate → conveyor_simulator.record_shots + sequential_firing_simulator.simulate_sequence → shooter_order_planner.plan_orders (pure shooter-order planning on synthetic board and shooters after sequential simulation; orders_evaluated/best_shooter_order present; gameplay_actions_performed remains False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
