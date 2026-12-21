# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-21

## Current offline verification baseline

- Full unit suite: **1980 tests collected, 1963 passed, 0 failures, 17 skipped** (python -m unittest discover)
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
Added edge-case regressions for conveyor_geometry.calculate_firing_geometry and audit_saved_calibration (TypeError on non-string segment / non-sequence / bool / non-finite numeric pairs; ValueError on unknown segment and non-positive image/grid dimensions; valid calls remain advisory with game_taps_enabled=False; inputs not mutated). GAME_TAPS_ENABLED remains False.

## Remaining offline work

- Additional edge-case regressions for remaining advisory modules (ongoing).
- Broader end-to-end fixture coverage (blocked on private Level 39 evidence).

## Blocked (requires external evidence)

- Android / Termux device validation with real screenshots and timings.
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels.
- Live-game conveyor timing and tile-removal semantics verification.

Offline/advisory scope only. No gameplay taps, automation, or purchases enabled. No device results or human labels fabricated.
