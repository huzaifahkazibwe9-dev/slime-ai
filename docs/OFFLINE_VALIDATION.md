# OFFLINE_VALIDATION.md

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-31, after adding snapshot_sync report wrappers)

- Full unit suite: 3185 tests, 0 failures, 17 skipped.
- GAME_TAPS_ENABLED remains False across all modules.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.
- All advisory and diagnostic paths keep GAME_TAPS_ENABLED = False, gameplay_verified = False, and live_execution_allowed = False.
- Synthetic edge-case regressions cover fail-closed TypeError/ValueError behaviour across dozens of modules.
- Non-breaking `*_report` wrappers provide structured ok/result/error + safety flags for key offline entry points without altering existing contracts.
- Latest: `synchronise_audit_report` and `synchronise_bundle_report` in snapshot_sync.py.

## Scope

Offline structural integrity, fail-closed input validation, and advisory simulation only.  
Does not establish live-game colour accuracy, conveyor mechanics, shooter identity, or Android/Termux readiness.

## Blockers

- Private Level 39 / conveyor fixtures required for the 17 skipped tests.
- Human-reviewed labels and real device capture evidence required before any claim of gameplay accuracy or live readiness.
- Android/Termux hardware and permissions required for any on-device validation.
