# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-28 (screenshot_ingestor corrupted-image edge cases)

## Current offline verification baseline

- Full unit suite: **Ran 2705 tests, 0 failures, 17 skipped** (python -m unittest discover; OK) after adding explicit gameplay_verified: False and live_execution_allowed: False to readiness_coordinator.assess (in addition to existing game_taps_enabled: False). Also updated a geometry_adapter edge-case test that still expected absence of the flags now present on conveyor_geometry results. Prior conveyor_geometry, evidence_coordinator, region_lane_mapper, occupancy_mask, observation_pipeline, region_graph/color_topology, edge_confidence, decision_planner, colour_mapping_auditor, and geometry_validation coverage remains intact.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
**Additional fail-closed edge cases for screenshot_ingestor:**
- Added regression tests that reject zero-byte files, non-image content, truncated image data, and bounds outside image dimensions.
- All cases raise before producing a board (UnidentifiedImageError or OSError / ValueError).
- Existing structural success path and safety posture unchanged.
- Full suite now: Ran 2705 tests, 0 failures, 17 skipped.

## Previous offline improvement
**Explicit fail-closed safety flags on readiness_coordinator:**  
- assess() now always returns gameplay_verified: False and live_execution_allowed: False (in addition to existing game_taps_enabled: False and autonomous_play_ready: False).  
- This closes a gap where absence of the standard keys could be misinterpreted.  
- Existing unit and edge-case tests updated to require the explicit False flags.  
- Inputs remain unmutated; structural readiness checks and diagnostic_ready status are unchanged.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only.

## Previous offline improvement
**Restored complete evidence_coordinator and hardened conveyor_geometry:**  
- Restored the full evidence_coordinator.py (including coordinate, staging/rollback, and CLI) that had been reduced to a partial/placeholder version, breaking imports of coordinate.  
- audit_transition and coordinate results / observation artefacts always include gameplay_verified: False and live_execution_allowed: False.  
- conveyor_geometry.calculate_firing_geometry now always returns gameplay_verified: False and live_execution_allowed: False.

## Safety
- GAME_TAPS_ENABLED remains False.
- No gameplay taps, live automation, or purchases enabled.
- No device results or human-reviewed labels fabricated.
