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

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-02):
- **1168 tests ran**
- 0 failures / 0 errors
- 17 skipped (private Level 39 vision, conveyor consistency, conveyor timeline, and reachability evidence fixtures are not present in the public repository)

This baseline follows successive TypeError fail-closed hardenings (most recently `sequential_firing_simulator.validate_shooter` and `validate_board` on non-string direction/colour/board cells and non-int lane/ammo, plus `firing_observation.validate_observation` on non-string position_id/direction, non-list/tuple cell, non-int ammo, and non-bool directly_observed, plus `snapshot_sync._parse_aware_timestamp` on non-string timestamps, plus `powerups.record_level_gold_reward` on non-int amount and `describe_power_up_use` on non-string name, plus `capture_provenance.parse_aware_capture_timestamp` and `validate_capture_session_id` on non-string inputs, `firing_adapter.evaluate_lane_target` on non-string simulator_direction and non-int lane, `ammo_reconciliation.validate_ammo_observation` on non-string position_id and `color_matcher.rgb_distance` on non-sequence/non-numeric inputs, plus earlier changes to `command_dispatcher`, `dynamic_multi_batch`, colour board validators, `firing_simulator`, `readiness_coordinator`, `planning_gate`, loaders, auditors, and synthetic offline pipeline tests). All safety flags remain disabled.

Historical incremental baselines from earlier commits on this branch are preserved in git history; they are not repeated here to avoid drift.

The 17 skipped tests are not counted as passing, and their private fixtures are not represented as public evidence.

## Diagnostic / dry-run path (when fixtures exist)

```bash
# Central diagnostics (legacy or observation mode)
python main.py

# With a screenshot observation (if available)
python main.py --observation data/board_observation_latest.json
```

## Safety reminders

- `GAME_TAPS_ENABLED` remains `False` in all supported entry points
- Planning and orchestration are dry-run only
- No command in this repository should tap the game or spend gold

## What this does **not** cover

- Real Android / Termux device behaviour
- Human-reviewed shooter identity labels
- Live conveyor timing under real game conditions
