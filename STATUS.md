# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-19

## Current offline verification baseline

- Full unit suite: **1772 tests collected, 1755 passed, 0 failures, 17 skipped** (python -m unittest discover)
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.
- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement

Added synthetic shooter-detector-readiness-occupancy advisory chain.

Chains `shooter_detector.validate_panel_image_size` to `readiness_coordinator.assess` and `occupancy_mask.build_occupancy_mask` on pure in-memory synthetic data. Confirms panel size validation remains advisory (does not grant shooter identity, colour truth, or gameplay access), readiness diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs (non-int dimensions, non-positive sizes, bad aspect ratios rejected).

Previous: synthetic identity-tracker-readiness-occupancy advisory chain.

Chains `identity_tracker.validate_observations` to `readiness_coordinator.assess` and `occupancy_mask.build_occupancy_mask` on pure in-memory synthetic data. Confirms identity validation remains advisory (returns error list only; no verified/gameplay flags claimed, no side effects), readiness diagnostic-only, occupancy provisional, inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed inputs (non-list, non-dict observations, bad shooters/positions rejected).

## Remaining offline work

- Additional edge-case regressions for remaining advisory modules (ongoing).
- Broader end-to-end fixture coverage (blocked on private Level 39 evidence).

## Blocked (requires external evidence)

- Android / Termux device validation with real screenshots and timings.
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels.
- Live-game conveyor timing and tile-removal semantics verification.

Offline/advisory scope only. No gameplay taps, automation, or purchases enabled. No device results or human labels fabricated.
