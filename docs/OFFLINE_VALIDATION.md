# OFFLINE_VALIDATION.md

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-30, after adding geometry_validation.validate_calibration_report and fixing evidence_coordinator.audit_transition_report)

- Full unit suite: 2848 tests, 0 failures, 17 skipped.
- GAME_TAPS_ENABLED remains False across all modules.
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
