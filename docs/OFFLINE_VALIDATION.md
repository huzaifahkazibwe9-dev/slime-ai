# Offline Validation Guide

This document describes the supported offline validation path for Slime AI.
It does **not** claim device validation or gameplay verification.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt` (`Pillow`, `numpy`)
- No live game interaction is performed by any command below

## Quick offline checks

```bash
# Syntax check of deployment scripts
bash -n build_pipeline.sh deploy_termux.sh

# Compile all Python modules
python -m compileall -q .

# Run the full unit test suite
python -m unittest discover -v
```

## Current verified baseline

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-12):

**1482 tests ran, 0 failures, 17 skipped**

- Extended synthetic offline end-to-end pipeline regressions for evolving_board_planner.plan_evolving_board (fail-closed TypeError/ValueError on non-GameState, non-positive max_nodes/beam_width, non-callable resolver; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled false, source_state_unchanged True, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Latest: Extended synthetic offline end-to-end pipeline regressions for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule (fail-closed TypeError/ValueError on non-GameState, non-positive max_nodes/beam_width, non-callable resolver, invalid config/board_plan; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled false, source_state_unchanged True, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for sequential_firing_simulator.simulate_sequence (fail-closed TypeError/ValueError on non-list boards/shooters, empty boards, invalid direction/lane/colour/ammo; advisory chain to occupancy_mask on pure in-memory synthetic board confirming gameplay_actions_performed false, original board unchanged, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for multi_batch_planner.simulate_batch_schedule (fail-closed TypeError on non-list records/batches, negative storage, non-bool reactivation, non-SimulatorConfig; advisory chain to occupancy_mask on pure in-memory synthetic records confirming schedule_valid/live_execution_allowed/gameplay_actions_performed/live_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for multi_batch_candidate_planner.plan_multi_batch_candidates (fail-closed TypeError/ValueError on non-GameState, non-positive max_candidates, non-SimulatorConfig; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for persistent_transition (fail-closed TypeError/ValueError on non-dict observations, incompatible calibration, invalid RGB; advisory chain to occupancy_mask on pure in-memory synthetic RGB observations confirming tile_removals_verified/board_transition_verified/game_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for colour_mapping_auditor.audit (fail-closed TypeError/ValueError/IndexError on invalid dict inputs, non-finite RGB, empty rankings; advisory chain to occupancy_mask on pure in-memory board confirming gameplay_verified/gameplay_taps_enabled false, results unverified, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for region_lane_mapper.map_lane_regions (fail-closed TypeError/ValueError on invalid board/graph/reachability; advisory chain to occupancy_mask on pure in-memory board confirming gameplay_verified/game_taps_enabled/planning_authorized false, checks pass, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for edge_change_guard.inspect_edge_changes (fail-closed TypeError/ValueError on non-list/empty/ragged/non-string/empty/whitespace/mismatched boards; advisory chain to occupancy_mask on pure in-memory boards confirming board_transition_verified / game_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions for region_graph.build_region_graph (fail-closed TypeError/ValueError on non-list/empty/ragged/non-string/empty/whitespace colour boards; advisory chain to occupancy_mask on pure in-memory board confirming gameplay_verified/game_taps_enabled false, region checks pass, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for identity_tracker.validate_observations (fail-closed TypeError on non-list/non-dict inputs; advisory chain to occupancy_mask on pure in-memory board confirming unverified identity errors reported, occupancy verified=False, inputs not mutated, no gameplay_verified or game_taps_enabled). No private fixtures. Offline/advisory only.

## Safety invariants verified offline

- `game_taps_enabled` remains false across synthetic and unit paths
- Modules that emit advisory reports do not claim `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError behaviour is exercised for malformed inputs in key modules before any filesystem or network access

## Private fixtures note

17 tests are skipped because they depend on private Level 39 / conveyor evidence fixtures that are not present in the public repository. They are not counted as passing.

## Remaining offline gaps

- Broader end-to-end offline pipeline fixtures
- Additional evidence-provenance edge cases
- Continuous documentation of blockers in STATUS.md
