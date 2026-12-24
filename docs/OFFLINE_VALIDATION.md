# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-24)

- Full unit suite: 2478 tests collected, 0 failures, 17 skipped.
- Latest addition: synthetic vision.classify_rgb → color_topology.analyze_board → color_components.find_components → region_graph.build_region_graph → region_detector.find_connected_regions → region_lane_mapper.map_lane_regions → edge_confidence.analyze_board → edge_change_guard.inspect_edge_changes → board_transition_auditor.audit_transition → colour_mapping_auditor.audit → readiness_coordinator.assess → occupancy_mask advisory chain (pure in-memory RGB classification assembled into a board, topology analyzed, components found, region graph built, connected regions detected, lane regions mapped, edge confidence analyzed, edge changes inspected on a second synthetic board, board transition audited, colour mapping audited on synthetic data, readiness assessed on synthetic GameState, then provisional occupancy, then synthetic ammo observation validated (verified remains False without full provenance); all advisory flags remain false). Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
