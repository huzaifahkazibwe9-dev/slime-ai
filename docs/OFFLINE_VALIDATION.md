# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-27)

- Full unit suite: 2668 tests, 0 failures, 17 skipped.
- Latest additions: synthetic observation_region_audit.audit_observation → ... → shooter_order_planner.plan_orders → readiness_coordinator.assess (pure readiness assessment on synthetic GameState and audit dicts after shooter-order planning; checks/diagnostic_ready present; game_taps_enabled/autonomous_play_ready remain False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator → select_group/tick + firing_simulator.simulate → conveyor_simulator.record_shots + sequential_firing_simulator.simulate_sequence → shooter_order_planner.plan_orders (pure shooter-order planning on synthetic board and shooters after sequential simulation; orders_evaluated/best_shooter_order present; gameplay_actions_performed remains False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator → select_group/tick + firing_simulator.simulate → conveyor_simulator.record_shots + sequential_firing_simulator.simulate_sequence (pure conveyor record_shots after select/tick and pure sequential multi-shooter firing simulation on synthetic board using geometry direction; simulation_only/live_taps_enabled remain False; original boards unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator → select_group/tick + firing_simulator.simulate (pure conveyor select/tick steps and pure firing simulation on synthetic board using geometry direction; simulation_only/live_taps_enabled remain False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry → conveyor_simulator.create_simulator (pure conveyor simulator construction on synthetic shooter records after firing-geometry calculation; simulation_only/live_taps_enabled remain False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report → conveyor_geometry.calculate_firing_geometry (pure firing-geometry calculation on synthetic screen/segment inputs after conveyor timeline construction; verified_screen_position/game_taps_enabled remain False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit → conveyor_timeline.build_timeline_report (pure conveyor timeline construction on synthetic observations after colour-mapping audit; identity_verified/gameplay_taps_enabled remain False; inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic observation_region_audit.audit_observation → colour_mapping_auditor.audit (pure colour-mapping proximity audit on synthetic board/shooter/mapping data after observation-region audit; gameplay_verified/gameplay_taps_enabled remain False; source inputs unchanged). Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
