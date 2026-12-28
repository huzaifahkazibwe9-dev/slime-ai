# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-28 (restored full evidence_coordinator + explicit flags on conveyor_geometry)

## Current offline verification baseline

- Full unit suite: **Ran 2701 tests, 0 failures, 17 skipped** (python -m unittest discover; OK) after restoring the complete evidence_coordinator module (audit_transition + coordinate) with explicit fail-closed safety flags, fixing an incomplete prior restore that broke imports, and adding explicit gameplay_verified / live_execution_allowed flags to conveyor_geometry.calculate_firing_geometry. Prior region_lane_mapper, occupancy_mask, observation_pipeline, region_graph/color_topology, edge_confidence, decision_planner, colour_mapping_auditor, geometry_validation, conveyor_consistency_auditor coverage remains intact.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
**Restored complete evidence_coordinator and hardened conveyor_geometry:**  
- Restored the full evidence_coordinator.py (including coordinate, staging/rollback, and CLI) that had been reduced to a partial/placeholder version, breaking imports of coordinate.  
- audit_transition and coordinate results / observation artefacts always include gameplay_verified: False and live_execution_allowed: False (in addition to existing game_taps_enabled, transition_verified, tile_removals_verified).  
- conveyor_geometry.calculate_firing_geometry now always returns gameplay_verified: False and live_execution_allowed: False.  
- Existing unit and fail-closed tests updated to require the explicit False flags. Inputs remain unmutated; structural results unchanged.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only.

## Previous offline improvement
**Explicit fail-closed safety flags on evidence_coordinator and observation_region_audit:**  
- (superseded by the full restore above)

## Safety
- GAME_TAPS_ENABLED remains False.
- No gameplay taps, live automation, or purchases enabled.
- No device results or human-reviewed labels fabricated.
