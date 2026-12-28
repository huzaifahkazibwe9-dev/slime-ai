# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-28, after region_graph and color_topology explicit flags)

- Full unit suite: 2696 tests, 0 failures, 17 skipped.
- Latest additions: explicit fail-closed safety flags (`live_execution_allowed: False`, `tile_removals_verified: False`, `board_transition_verified: False`) on region_graph.build_region_graph and color_topology.analyze_board (in addition to existing `gameplay_verified: False` and `game_taps_enabled: False`). Existing unit and edge-case tests now require the explicit False flags. Previous: edge_confidence + decision_planner. Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
