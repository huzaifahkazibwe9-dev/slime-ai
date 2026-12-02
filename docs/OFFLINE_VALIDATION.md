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

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-03):
- **1175 tests ran**
- 0 failures / 0 errors
- 17 skipped (private Level 39 vision, conveyor consistency, conveyor timeline, and reachability evidence fixtures are not present in the public repository)

This baseline follows successive TypeError fail-closed hardenings (most recently a resource_manager TypeError regression in the synthetic offline pipeline, plus previous annotation_validator.validate_annotation type checks for non-dict/non-path inputs, plus previous calibrate_shooter_panel.create_preview type checks for step, max_width, source and output, board_loader.load_board type checks for structural containers and nested fields, geometry_validation.validate_calibration, reachability_confidence.annotate_report and observation_confidence type checks for report/board/matrix containers, GameState.__post_init__ type checks for board/shooters/conveyor/storage, shooter_order_planner.prepare_groups and capacity_aware_evolving_planner type checks) and the addition of synthetic end-to-end regressions for powerup_planner.evaluate_powerup_candidates, solver.simulate_shot, planner.plan_next_move, decision_planner.plan_next_decision, and evolving_board_planner.plan_evolving_board on minimal in-memory GameState. All safety flags remain disabled.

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
