# OFFLINE_VALIDATION.md

This document records the current offline, independently verifiable status of the slime-ai puzzle-solving system on the reliability-offline-hardening-2026-11 branch.

## Verified baseline (2026-12-20)

| Metric | Value |
|--------|-------|
| Tests collected | 1817 |
| Passed | 1800 |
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
Latest: synthetic reachability-confidence-readiness-occupancy advisory chain (reachability_confidence.annotate_report -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

Previous: synthetic command-dispatcher-readiness-occupancy advisory chain (command_dispatcher.send_command -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

Previous: synthetic palette-calibration-readiness-occupancy advisory chain (palette_calibration.calibrate_palette -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures.

Previous: synthetic level-loader-readiness-occupancy advisory chain (level_loader.load_level -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Previous: synthetic multi-step removal integration advisory chain (color_components + color_topology + region_graph + dynamic_board_simulator.simulate_dynamic_board -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Previous: synthetic geometry-adapter-readiness-occupancy advisory chain (geometry_adapter.apply_geometry -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Previous: synthetic vision-validator-readiness-occupancy advisory chain (vision_validator.audit_data -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Previous: synthetic screenshot-observation-loader-readiness-occupancy advisory chain (screenshot_observation_loader.load_observed_level -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Latest: synthetic execution-engine-readiness-occupancy advisory chain (execution_engine.run_dry_simulation -> readiness.assess -> occupancy_mask.build_occupancy_mask).
Previous: synthetic sequential-firing-simulator-readiness-occupancy advisory chain (sequential_firing_simulator.simulate_sequence -> readiness.assess -> occupancy_mask.build_occupancy_mask).
Previous: synthetic conveyor-simulator-readiness-occupancy advisory chain (conveyor_simulator.create_simulator / report -> readiness.assess -> occupancy_mask.build_occupancy_mask).
Previous: synthetic powerups-readiness-occupancy advisory chain (powerups.purchase_plan / describe_power_up_use -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Latest: synthetic snapshot-sync-audit-readiness-occupancy advisory chain (snapshot_sync.synchronise_audit -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Latest: synthetic color-topology-region-readiness-occupancy advisory chain (color_topology.analyze_board -> region_graph.build_region_graph -> readiness.assess -> occupancy_mask.build_occupancy_mask).


Latest: synthetic evidence-coordinator-audit-transition-readiness-occupancy advisory chain (evidence_coordinator.audit_transition -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Previous: synthetic calibrate-shooter-panel-readiness-occupancy advisory chain (calibrate_shooter_panel.create_preview -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Previous: synthetic powerup-planner-readiness-occupancy advisory chain (powerup_planner.evaluate_powerup_candidates -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Previous: synthetic persistent-transition-readiness-occupancy advisory chain (persistent_transition.persistent_transition -> readiness.assess -> occupancy_mask.build_occupancy_mask).

Multiple modules have been chained to `readiness_coordinator.assess` and `occupancy_mask.build_occupancy_mask` (and similar) using only pure in-memory synthetic data. Each chain confirms:

- The source analysis remains advisory / provisional.
- Readiness stays diagnostic-only (`diagnostic_ready` may be true on valid 35×35 states; `game_taps_enabled` and `autonomous_play_ready` remain false).
- Occupancy mask remains unverified.
- Fail-closed behaviour on bad inputs.

Latest addition: calibrate-shooter-panel readiness-occupancy chain
(`calibrate_shooter_panel.create_preview` → `assess` → `build_occupancy_mask`).

Previous: powerup-planner readiness-occupancy chain
(`powerup_planner.evaluate_powerup_candidates` → `assess` → `build_occupancy_mask`).

Previous: persistent-transition readiness-occupancy chain
(`persistent_transition.persistent_transition` → `assess` → `build_occupancy_mask`).

Previous: controller readiness-occupancy chain
(`controller.SlimeController.status` → `assess` → `build_occupancy_mask`).

Previous: planner readiness-occupancy chain
(`planner.evaluate_group` / `available_groups` → `assess` → `build_occupancy_mask`).

Previous: solver readiness-occupancy chain
(`solver.simulate_shot` → `assess` → `build_occupancy_mask`).

Previous: shooter-detector readiness-occupancy chain
(`shooter_detector.validate_panel_image_size` → `assess` → `build_occupancy_mask`).

Previous: identity-tracker readiness-occupancy chain
(`identity_tracker.validate_observations` → `assess` → `build_occupancy_mask`).

Previous: firing-observation readiness-occupancy chain
(`firing_observation.validate_observation` → `assess` → `build_occupancy_mask`).

Previous: color-components readiness-occupancy chain
(`color_components.find_components` → `assess` → `build_occupancy_mask`).

## How to re-verify

```bash
python -m unittest discover
```

All tests are offline and use only synthetic or public fixtures.
