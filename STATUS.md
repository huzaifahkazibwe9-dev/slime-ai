# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-28 (explicit live_execution_allowed on screenshot_ingestor, palette_calibration, screenshot_observation_loader)

## Current offline verification baseline

- Full unit suite: **Ran 2707 tests, 0 failures, 17 skipped** (python -m unittest discover; OK) after adding explicit live_execution_allowed: False to screenshot_ingestor.ingest, palette_calibration reports, and screenshot_observation_loader audit results. Prior observation_region_audit, reachability_confidence, firing_simulator, persistent_transition, storage_rule_audit, color_matcher, planning_gate, readiness_coordinator, conveyor_geometry, evidence_coordinator, region_lane_mapper, occupancy_mask, observation_pipeline, region_graph/color_topology, edge_confidence, decision_planner, colour_mapping_auditor, and geometry_validation coverage remains intact.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
**Explicit fail-closed safety flags on screenshot ingestion and calibration paths:**  
- screenshot_ingestor.ingest now always returns live_execution_allowed: False (in addition to existing gameplay_verified: False and game_taps_enabled: False) and returns the result dict for verification.  
- palette_calibration reports now always include live_execution_allowed: False.  
- screenshot_observation_loader audit results now always include live_execution_allowed: False.  
- This closes gaps where absence of the standard key could be misinterpreted.  
- Existing unit and advisory-chain tests updated where they enumerate required False flags; a new regression exercises the ingest path.  
- Inputs remain unmutated; structural extraction and provisional calibration results are unchanged.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only.

## Previous offline improvement
**Explicit fail-closed safety flags on observation_region_audit:**  
- observation_region_audit.audit_observation now always returns live_execution_allowed: False (in addition to existing gameplay_verified: False and game_taps_enabled: False).  
- Existing unit, edge-case, and advisory-chain tests updated to require the explicit False flag.  
- Inputs remain unmutated; structural region graph results are unchanged.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only.

## Safety
- GAME_TAPS_ENABLED remains False.
- No gameplay taps, live automation, or purchases enabled.
- No device results or human-reviewed labels fabricated.
