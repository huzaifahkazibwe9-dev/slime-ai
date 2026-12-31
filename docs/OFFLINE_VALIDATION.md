# OFFLINE_VALIDATION.md

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-31, after adding color_matcher.build_color_match_candidates_report wrapper)

- Full unit suite: 3237 tests, 0 failures, 17 skipped.
- GAME_TAPS_ENABLED remains False across all modules.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.
- All advisory and diagnostic paths keep GAME_TAPS_ENABLED = False, gameplay_verified = False, and live_execution_allowed = False.
- Synthetic edge-case regressions cover fail-closed TypeError/ValueError behaviour across dozens of modules.
- Non-breaking `*_report` wrappers provide structured ok/result/error + safety flags for key offline entry points (including the new color_matcher and screenshot_diff wrappers, prior create_preview_report, prior controller and orchestration wrappers) without altering existing contracts.

## Scope

Offline structural integrity, fail-closed input validation, and advisory simulation only.  
Does not establish live-game colour accuracy, conveyor mechanics, shooter identity, or Android/Termux readiness.

## Blockers

- Private evidence fixtures for Level 39 and conveyor observations.
- Human-reviewed labels for shooter identity, colour, ammunition, and bonded groups.
- Device-side screenshots, timings, and failure modes.
