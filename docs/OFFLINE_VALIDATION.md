# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-26)

- Full unit suite: 2579 tests, 0 failures, 17 skipped.
- Latest additions: synthetic vision→…→region_graph.build_region_graph → edge_confidence.analyze_board (structural edge-confidence analysis on synthetic incomplete board; tile_removals_verified=False, board_transition_verified=False, game_taps_enabled=False). Pure in-memory only. GAME_TAPS_ENABLED remains False.
- Previous latest: synthetic vision→…→region_detector.find_connected_regions → region_graph.build_region_graph (structural region-adjacency graph on synthetic incomplete board; gameplay_verified=False, game_taps_enabled=False). Pure in-memory only. GAME_TAPS_ENABLED remains False.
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
