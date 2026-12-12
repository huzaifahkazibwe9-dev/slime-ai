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

**1486 tests ran, 0 failures, 17 skipped**

- Extended synthetic offline end-to-end pipeline regressions for powerup_planner.evaluate_powerup_candidates (fail-closed TypeError on non-GameState and invalid board; advisory chain to occupancy_mask on pure in-memory synthetic data; safety flags remain false). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for conveyor_simulator.create_simulator (fail-closed TypeError/ValueError paths; advisory chain to occupancy_mask on pure in-memory synthetic data; safety flags remain false). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for dynamic_board_simulator.simulate_dynamic_board (fail-closed TypeError/ValueError on non-GameState, non-bool consume_state, unknown shooter, non-positive/non-int max_shots; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming gameplay_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled false, source_state_unchanged True, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule and evolving_board_planner.plan_evolving_board (fail-closed TypeError/ValueError paths; advisory chains to occupancy_mask; safety flags remain false). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions across sequential_firing_simulator, multi_batch_planner, multi_batch_candidate_planner, persistent_transition, board_transition_auditor, colour_mapping_auditor, region_lane_mapper, edge_change_guard, region_graph, identity_tracker and related modules (each with fail-closed checks and occupancy_mask advisory chains on pure in-memory data). No private fixtures. Offline/advisory only.

## Safety invariants verified offline

- `game_taps_enabled` remains false across synthetic and unit paths
- Modules that emit advisory reports do not claim `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError behaviour is exercised for malformed inputs in key modules before any filesystem or network access
