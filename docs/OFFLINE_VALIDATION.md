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
- **1200 tests ran**
- 0 failures / 0 errors
- 17 skipped (private Level 39 vision, conveyor consistency, conveyor timeline, and reachability evidence fixtures are not present in the public repository)

This baseline follows successive TypeError fail-closed hardenings and the addition of synthetic end-to-end regressions (most recently evidence_coordinator.audit_transition TypeError coverage for non-list rows and non-string non-None cells, plus prior color_topology.analyze_board synthetic fail-closed coverage (non-list board/rows/non-string cells) plus prior region_graph.build_region_graph and identity_tracker checks; prior edge_change_guard cell-type TypeError hardening for non-string non-None values, with empty/whitespace remaining ValueError and dead code removed; prior color_components, colour_mapping and vision checks remain). All safety flags remain disabled.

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
