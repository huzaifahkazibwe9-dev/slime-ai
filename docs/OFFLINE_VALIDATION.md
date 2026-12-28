# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-28, after evidence_coordinator + observation_region_audit explicit flags)

- Full unit suite: 2701 tests, 0 failures, 17 skipped.
- Latest additions: explicit fail-closed safety flags (`live_execution_allowed: False`, and where missing `gameplay_verified: False`) on evidence_coordinator.audit_transition / coordinate and observation_region_audit.audit_observation (in addition to existing game_taps_enabled: False). Existing unit, fail-closed, edge-case, and advisory-chain tests now require the explicit False flags. Previous: region_lane_mapper, occupancy_mask, observation_pipeline, region_graph and color_topology. Pure in-memory / offline artefact staging only. GAME_TAPS_ENABLED remains False.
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
