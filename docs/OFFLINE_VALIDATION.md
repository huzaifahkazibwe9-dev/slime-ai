# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-28, after restoring full screenshot_ingestor and screenshot_observation_loader with explicit live_execution_allowed)

- Full unit suite: 2707 tests, 0 failures, 17 skipped.
- Latest additions: restored complete screenshot_ingestor and screenshot_observation_loader implementations (previously truncated to PLACEHOLDER) with explicit live_execution_allowed: False. Prior: flags on palette_calibration reports and observation_region_audit. Prior: flags on observation_region_audit.audit_observation. Prior: flags on reachability_confidence and firing_simulator, restored complete planning_gate.evaluate_planning and flags on color_components. Existing unit, edge-case, and advisory-chain tests now require the explicit False flags. Previous: persistent_transition, storage_rule_audit, color_matcher, planning_gate, screenshot_ingestor edge cases, readiness_coordinator, conveyor_geometry, evidence_coordinator, region_lane_mapper, occupancy_mask, observation_pipeline, region_graph and color_topology. Pure in-memory / offline artefact staging only. GAME_TAPS_ENABLED remains False.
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
