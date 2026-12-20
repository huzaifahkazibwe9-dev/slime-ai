# OFFLINE_VALIDATION.md

This document records the current offline, independently verifiable status of the slime-ai puzzle-solving system on the reliability-offline-hardening-2026-11 branch.

## Verified baseline (2026-12-21)

| Metric | Value |
|--------|-------|
| Tests collected | 1959 |
| Passed | 1942 |
| Failed | 0 |
| Skipped | 17 |
| Command | `python -m unittest discover` |

Skipped tests are evidence-gated on private Level 39 / conveyor fixtures that are not in the public repository. They are not counted as passing.

## Safety invariants (verified by tests)

- `GAME_TAPS_ENABLED` remains `False` in all modules and after every advisory chain.
- No module sets `gameplay_verified = True`, `live_execution_allowed = True`, or equivalent on synthetic data.
- Key entry points fail closed with `TypeError` / `ValueError` on malformed inputs before filesystem or side-effect access.
- Source inputs (boards, GameState, observations) are not mutated by advisory functions.

## Synthetic advisory chains
Latest: additional edge-case regressions for evolving_board_planner.plan_evolving_board (fail-closed on non-GameState, invalid GameState, non-callable resolver, invalid limit types/values; non-iterable resolver raises TypeError; inputs not mutated; safety flags false; GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for powerup_planner.score_powerup_candidates and evaluate_powerup_candidates (fail-closed on non-dict/ineligible results, invalid weights, non-inventory; inputs not mutated; safety flags false; GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for decision_planner.plan_next_decision (fail-closed on non-PowerUpInventory inventory, bool reports; safety flags remain False; inputs not mutated; GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for reachability_auditor.trace_lane and audit (fail-closed TypeError/ValueError on malformed boards, first_cell, direction, target_colour, and non-dict audit inputs; None cells allowed as empty; valid traces remain advisory with no gameplay flags; inputs not mutated; GAME_TAPS_ENABLED remains False).
Previous:
Latest: additional edge-case regressions for occupancy_mask.build_occupancy_mask (fail-closed TypeError/ValueError on non-list rows, nested/container/bool/float cells, empty/zero-width/ragged/whitespace labels; valid masks remain provisional verified=False; inputs not mutated; GAME_TAPS_ENABLED remains False).
Previous: additional edge-case regressions for board_transition_auditor.audit_transition (fail-closed TypeError/ValueError on malformed boards, non-string cells, empty/whitespace, mismatched dimensions; advisory reports remain provisional with no gameplay flags).
Previous: additional edge-case regressions for region_detector.find_connected_regions (fail-closed TypeError/ValueError on malformed boards, non-string background and cells; empty/whitespace treated as background; advisory regions remain provisional).
Previous: additional edge-case regressions for palette_calibration.calibrate_palette (fail-closed TypeError/ValueError on malformed board, RGB shape, and shooter inputs; advisory reports remain provisional with game_taps_enabled=False).
Previous: additional edge-case regressions for powerups.can_afford / purchase_plan / describe_power_up_use (TypeError on non-string names; unknown/empty names handled; validate rejects negative/bool resource values; remains pure advisory, no game action performed).
Previous: additional edge-case regressions for resource_manager.set_mode / can_process (TypeError on non-string, ValueError on empty/whitespace; remains pure advisory).
Previous: additional edge-case regressions for colour_mapping_auditor.distance / _valid_rgb (malformed RGB inputs fail-closed).
Previous: additional edge-case regressions for vision_validator.classify_rgb / audit_data (TypeError/ValueError on malformed RGB and non-dict inputs; invalid grid_size fail-closed; remains pure advisory). Previous: additional edge-case regressions for firing_observation.validate_observation (TypeError on bad types; non-decreasing ammo rejected; remains pure advisory).

Previous: synthetic accessibility-utils-readiness-occupancy advisory chain (accessibility_utils.normalize_accessible_ids -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

## How to re-verify

```bash
python -m unittest discover
```

All tests are offline and use only synthetic or public fixtures.
