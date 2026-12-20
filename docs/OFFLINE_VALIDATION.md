# OFFLINE_VALIDATION.md

This document records the current offline, independently verifiable status of the slime-ai puzzle-solving system on the reliability-offline-hardening-2026-11 branch.

## Verified baseline (2026-12-20)

| Metric | Value |
|--------|-------|
| Tests collected | 1889 |
| Passed | 1872 |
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
Latest: additional edge-case regressions for board_transition_auditor.audit_transition (fail-closed TypeError/ValueError on malformed boards, non-string cells, empty/whitespace, mismatched dimensions; advisory reports remain provisional with no gameplay flags).
Previous: additional edge-case regressions for region_detector.find_connected_regions (fail-closed TypeError/ValueError on malformed boards, non-string background and cells; empty/whitespace treated as background; advisory regions remain provisional).
Previous: additional edge-case regressions for palette_calibration.calibrate_palette (fail-closed TypeError/ValueError on malformed board, RGB shape, and shooter inputs; advisory reports remain provisional with game_taps_enabled=False).
Previous: additional edge-case regressions for powerups.can_afford / purchase_plan / describe_power_up_use (TypeError on non-string names; unknown/empty names handled; validate rejects negative/bool resource values; remains pure advisory, no game action performed).
Previous: additional edge-case regressions for resource_manager.set_mode / can_process (TypeError on non-string, ValueError on empty/whitespace; remains pure advisory).
Previous: additional edge-case regressions for colour_mapping_auditor.distance / _valid_rgb (malformed RGB inputs fail-closed).
Previous: additional edge-case regressions for vision_validator.classify_rgb / audit_data (TypeError/ValueError on malformed RGB and non-dict inputs; invalid grid_size fail-closed; remains pure advisory). Previous: additional edge-case regressions for firing_observation.validate_observation (TypeError on bad types; non-decreasing ammo rejected; remains pure advisory).

Previous: synthetic accessibility-utils-readiness-occupancy advisory chain (accessibility_utils.normalize_accessible_ids -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

Previous: synthetic timeline-consistency-readiness-occupancy advisory chain (conveyor_timeline.build_timeline_report -> conveyor_consistency_auditor.build_consistency_report -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

Previous: synthetic conveyor-identity-matcher-readiness-occupancy advisory chain (conveyor_identity_matcher.validate_visual_observations / validate_visual_provenance -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

Previous: synthetic stable-core-auditor readiness-occupancy advisory chain (stable_core_auditor.audit_pair -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic numpy arrays only; no private screenshots or device interaction.

Previous: synthetic reachability-confidence-readiness-occupancy advisory chain (reachability_confidence.annotate_report -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

Previous: synthetic command-dispatcher-readiness-occupancy advisory chain (command_dispatcher.send_command -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

## How to re-verify

```bash
python -m unittest discover
```

All tests are offline and use only synthetic or public fixtures.
