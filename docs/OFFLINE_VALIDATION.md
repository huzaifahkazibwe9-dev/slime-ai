# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-28, after screenshot_ingestor corrupted-image edge cases)

- Full unit suite: 2705 tests, 0 failures, 17 skipped.
- Latest additions: additional fail-closed edge-case regressions for corrupted/truncated/zero-byte images in screenshot_ingestor.extract_board. Prior: explicit fail-closed safety flags (`gameplay_verified: False`, `live_execution_allowed: False`) on readiness_coordinator.assess (in addition to existing game_taps_enabled: False). Existing unit and edge-case tests now require the explicit False flags. Previous: conveyor_geometry, evidence_coordinator, region_lane_mapper, occupancy_mask, observation_pipeline, region_graph and color_topology. Pure in-memory / offline artefact staging only. GAME_TAPS_ENABLED remains False.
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
