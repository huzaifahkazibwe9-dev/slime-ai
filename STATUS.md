# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-21

## Current offline verification baseline

- Full unit suite: **2022 tests collected, 2005 passed, 0 failures, 17 skipped** (python -m unittest discover)
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
Added edge-case regressions for identity_tracker.validate_observations (non-list observations raise TypeError; non-dict items raise TypeError; bool/non-True verified flags rejected as unverified; non-string position/shooter IDs treated as unknown; empty list accepted; valid pure synthetic path leaves inputs unmutated and GAME_TAPS_ENABLED remains False).

## Remaining offline work

- Additional edge-case regressions for remaining advisory modules (ongoing).
- Broader end-to-end fixture coverage (blocked on private Level 39 evidence).

## Blocked (requires external evidence)

- Android / Termux device validation with real screenshots and timings.
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels.
- Live-game conveyor timing and tile-removal semantics verification.

Offline/advisory scope only. No gameplay taps, automation, or purchases enabled. No device results or human labels fabricated.