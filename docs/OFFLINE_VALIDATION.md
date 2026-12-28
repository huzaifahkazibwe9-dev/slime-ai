# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-28, after persistent_transition and storage_rule_audit explicit flags)

- Full unit suite: 2705 tests, 0 failures, 17 skipped.
- Latest additions: explicit fail-closed safety flags (`gameplay_verified: False`, `live_execution_allowed: False`) on persistent_transition and storage_rule_audit.audit_storage_rules (in addition to existing verification flags). Existing unit, edge-case, and advisory-chain tests now require the explicit False flags. Previous: color_matcher, planning_gate, screenshot_ingestor edge cases, readiness_coordinator, conveyor_geometry, evidence_coordinator, region_lane_mapper, occupancy_mask, observation_pipeline, region_graph and color_topology. Pure in-memory / offline artefact staging only. GAME_TAPS_ENABLED remains False.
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
