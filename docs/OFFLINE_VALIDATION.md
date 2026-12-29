# Offline Validation

Branch: reliability-offline-hardening-2026-11


## Current baseline (2026-12-29, after adding firing_observation.validate_observation_report with safety flags)

- Full unit suite: 2739 tests, 0 failures, 17 skipped.
- Latest additions: firing_observation.validate_observation_report wraps validate_observation and returns a dict with ok, message, game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False. Prior: capture_provenance report wrappers (parse_aware_capture_timestamp_report, validate_capture_session_id_report, parse_exif_capture_time_report) return dicts with explicit game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False. Prior: conveyor_identity_matcher main() validation-failure and candidate-tracking reports now include canonical game_taps_enabled: False. Pure in-memory / offline artefact staging only. GAME_TAPS_ENABLED remains False.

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
