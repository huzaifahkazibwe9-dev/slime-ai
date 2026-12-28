# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-28 (restored full screenshot_ingestor and screenshot_observation_loader with explicit live_execution_allowed)

## Current offline verification baseline

- Full unit suite: **Ran 2707 tests, 0 failures, 17 skipped** (python -m unittest discover; OK) after restoring the complete implementations of screenshot_ingestor and screenshot_observation_loader (previously truncated to PLACEHOLDER) and ensuring both always return live_execution_allowed: False. Prior palette_calibration, observation_region_audit, reachability_confidence, firing_simulator, persistent_transition, storage_rule_audit, color_matcher, planning_gate, readiness_coordinator, conveyor_geometry, evidence_coordinator, region_lane_mapper, occupancy_mask, observation_pipeline, region_graph/color_topology, edge_confidence, decision_planner, colour_mapping_auditor, and geometry_validation coverage remains intact.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
**Restored truncated screenshot ingestion and observation-loader modules with explicit fail-closed safety flags:**  
- screenshot_ingestor.py was restored from the last complete version and now always includes live_execution_allowed: False in the ingest result dict; ingest returns the result for verification. extract_board now raises IsADirectoryError on directory paths.  
- screenshot_observation_loader.py was restored from the last complete version; the audit dict always includes live_execution_allowed: False.  
- Unit tests updated to require the explicit flag. Inputs remain unmutated; structural extraction and integration results are unchanged.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only.

## Previous offline improvement
**Explicit fail-closed safety flags on screenshot ingestion and calibration paths:**  
- (Prior incomplete push that truncated the files; now corrected by this restoration.)

## Safety
- GAME_TAPS_ENABLED remains False.
- No gameplay taps, live automation, or purchases enabled.
- No device results or human-reviewed labels fabricated.
