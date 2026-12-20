# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-21

## Current offline verification baseline

- Full unit suite: **1959 tests collected, 1942 passed, 0 failures, 17 skipped** (python -m unittest discover)

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
Added additional edge-case regressions for evolving_board_planner.plan_evolving_board (non-GameState and invalid GameState fail closed; non-callable resolver and invalid limit types/values rejected; resolver returning non-iterable raises TypeError; inputs not mutated; safety/game-action flags remain false; GAME_TAPS_ENABLED remains False).

Previous:
Added additional edge-case regressions for powerup_planner.score_powerup_candidates and evaluate_powerup_candidates (non-dict/ineligible results and invalid weights fail closed; non-PowerUpInventory rejected with INVALID_RESOURCE_STATE; inputs not mutated; safety/game-action flags remain false; GAME_TAPS_ENABLED remains False; malformed hidden circles ignored).

Previous:
Added additional edge-case regressions for decision_planner.plan_next_decision (non-PowerUpInventory inventory fails closed to INVALID_RESOURCE_STATE; bool reports rejected with TypeError; safety flags always False; inputs not mutated; GAME_TAPS_ENABLED remains False).

Previous:
Added additional edge-case regressions for reachability_auditor.trace_lane and audit (TypeError on non-list board/rows/non-dict inputs, non-string/non-int first_cell components, invalid direction/target; ValueError on empty/ragged/whitespace/out-of-bounds; None cells allowed as empty; valid traces remain advisory with no gameplay flags; inputs not mutated; GAME_TAPS_ENABLED remains False).

Previous:
Added additional edge-case regressions for edge_confidence.analyze_board (TypeError on non-list board/rows and non-string cells; ValueError on empty/zero-width/ragged/whitespace labels; boundary/interior classification; valid analysis remains advisory with game_taps_enabled=False; inputs not mutated; GAME_TAPS_ENABLED remains False).

Previous:
Added additional edge-case regressions for color_components.find_components (TypeError on non-list board/rows/non-string cells; ValueError on ragged/empty/whitespace labels; empty board returns {}; valid components sorted by size, edge-touch flags correct, no verification/gameplay flags, inputs not mutated; GAME_TAPS_ENABLED remains False). Also fixed a syntax error and incorrect nested-list assertion in the previously committed occupancy_mask edge-case test so the suite remains fully runnable.

Added additional edge-case regressions for occupancy_mask.build_occupancy_mask (TypeError on non-list rows, nested/container/bool/float cells; ValueError on empty/zero-width/ragged/whitespace labels; valid masks remain provisional verified=False with no gameplay flags; inputs not mutated; GAME_TAPS_ENABLED remains False).

Previous:
Added additional edge-case regressions for board_transition_auditor.audit_transition (TypeError on non-list boards/rows, non-string/non-None cells; ValueError on empty/whitespace/mismatched dimensions; valid removals remain advisory with no gameplay flags; inputs not mutated; GAME_TAPS_ENABLED remains False).

Previous:
Added additional edge-case regressions for region_detector.find_connected_regions (TypeError on non-list board, non-list rows, non-string background, non-string cells; ValueError on empty/ragged/zero-width; empty/whitespace cells treated as background; valid calls return advisory regions with no verification flags; inputs not mutated; GAME_TAPS_ENABLED remains False).

Previous:
Added additional edge-case regressions for palette_calibration.calibrate_palette (TypeError on non-list board/shooters, non-dict shooters; ValueError on empty/ragged board, wrong RGB shape, missing/invalid shooter RGB; valid calls return provisional advisory reports with game_taps_enabled=False; inputs not mutated).

Previous:
Added additional edge-case regressions for powerups.can_afford / purchase_plan / describe_power_up_use and validate (TypeError on non-string names; unknown names return None/UNKNOWN; negative/bool charges/prices/slots rejected by validate; extra_tray non-positive slots unobserved; magic_glove accepts any non-None circle without action; remains pure advisory, no gameplay action performed).

Previous:
Added additional edge-case regressions for resource_manager.set_mode and can_process (TypeError on non-string mode/task; ValueError on empty/whitespace mode; remains pure advisory; GAME_TAPS_ENABLED stays False; status remains safe after rejects).

Previous:
Added additional edge-case regressions for colour_mapping_auditor.distance and _valid_rgb (TypeError/ValueError on malformed RGB inputs; remains pure advisory; GAME_TAPS_ENABLED stays False).

Previous:
Added additional edge-case regressions for vision_validator.classify_rgb and audit_data (TypeError on non-sequence/non-numeric/bool channels; ValueError on wrong length/non-finite; audit_data rejects non-dict and invalid grid_size; remains pure advisory; GAME_TAPS_ENABLED stays False; safety flags remain false).

## Remaining offline work

- Additional edge-case regressions for remaining advisory modules (ongoing).
- Broader end-to-end fixture coverage (blocked on private Level 39 evidence).

## Blocked (requires external evidence)

- Android / Termux device validation with real screenshots and timings.
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels.
- Live-game conveyor timing and tile-removal semantics verification.

Offline/advisory scope only. No gameplay taps, automation, or purchases enabled. No device results or human labels fabricated.
