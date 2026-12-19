# OFFLINE_VALIDATION.md

This document records the current offline, independently verifiable status of the slime-ai puzzle-solving system on the reliability-offline-hardening-2026-11 branch.

## Verified baseline (2026-12-19)

| Metric | Value |
|--------|-------|
| Tests collected | 1772 |
| Passed | 1755 |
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

Multiple modules have been chained to `readiness_coordinator.assess` and `occupancy_mask.build_occupancy_mask` (and similar) using only pure in-memory synthetic data. Each chain confirms:

- The source analysis remains advisory / provisional.
- Readiness stays diagnostic-only (`diagnostic_ready` may be true on valid 35×35 states; `game_taps_enabled` and `autonomous_play_ready` remain false).
- Occupancy mask remains unverified.
- Fail-closed behaviour on bad inputs.

Latest addition: shooter-detector readiness-occupancy chain
(`shooter_detector.validate_panel_image_size` → `assess` → `build_occupancy_mask`).

Previous: identity-tracker readiness-occupancy chain
(`identity_tracker.validate_observations` → `assess` → `build_occupancy_mask`).
(`shooter_detector.validate_panel_image_size` → `assess` → `build_occupancy_mask`).

Previous: firing-observation readiness-occupancy chain
(`firing_observation.validate_observation` → `assess` → `build_occupancy_mask`).

Previous: color-components readiness-occupancy chain
(`color_components.find_components` → `assess` → `build_occupancy_mask`).

Previous: vision-validator readiness-occupancy chain
(`vision_validator.audit_data` → `assess` → `build_occupancy_mask`).

Previous: observation-region-audit readiness-occupancy chain
(`observation_region_audit.audit_observation` → `assess` → `build_occupancy_mask`).

Previous: capture-provenance readiness-occupancy chain
(`capture_provenance.parse_exif_capture_time` / `parse_aware_capture_timestamp` / `validate_capture_session_id` → `assess` → `build_occupancy_mask`).

Previous: screenshot-ingestor readiness-occupancy chain
(`screenshot_ingestor.classify_rgb` / `median_rgb` → `assess` → `build_occupancy_mask`).

Previous: observation-pipeline readiness-occupancy chain
(`observation_pipeline.evaluate_observations` → `assess` → `build_occupancy_mask`).

Previous: board-loader readiness-occupancy chain
(`board_loader.load_board` → `assess` → `build_occupancy_mask`).

Previous: conveyor-geometry readiness-occupancy chain
(`conveyor_geometry.calculate_firing_geometry` → `assess` → `build_occupancy_mask`).

Previous: conveyor-consistency-auditor readiness-occupancy chain
(`conveyor_consistency_auditor.build_consistency_report` → `assess` → `build_occupancy_mask`).

Previous: firing-adapter readiness-occupancy chain
(`firing_adapter.evaluate_lane_target` → `assess` → `build_occupancy_mask`).

Previous: learner readiness-occupancy chain
(`learner.Learner.record` / `confidence` → `assess` → `build_occupancy_mask`).

## What is not claimed

- Real-device screenshot accuracy, timing, or conveyor behaviour.
- Human-reviewed colour, shooter, ammunition, or bonded-group labels.
- Live gameplay correctness or solvability of real levels.
- Any form of automated tapping, purchasing, or game interaction.

These require external hardware evidence and human annotation that are intentionally absent from the public repository.

## How to reproduce

```bash
python -m unittest discover
```

All tests are offline and use only synthetic or public fixtures.
