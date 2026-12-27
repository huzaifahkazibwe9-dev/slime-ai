# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-27, after occupancy mask chain extension)

- Full unit suite: 2687 tests, 0 failures, 17 skipped.
- Latest additions: synthetic evidence_coordinator.audit_transition → accessibility_auditor.audit_accessibility → occupancy_mask.build_occupancy_mask (pure accessibility audit on a synthetic GameState after board-transition evidence; eligible_groups present; evidence_verified and live_execution_allowed remain False; source_state_unchanged True; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator → select_group/tick + firing_simulator.simulate → conveyor_simulator.record_shots + sequential_firing_simulator.simulate_sequence → shooter_order_planner.plan_orders → ammo_reconciliation.reconcile_simulated_ammo + validate_ammo_observation → evidence_coordinator.audit_transition (pure evidence-coordinator board-transition audit after ammunition reconciliation; transition_verified and tile_removals_verified remain False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
