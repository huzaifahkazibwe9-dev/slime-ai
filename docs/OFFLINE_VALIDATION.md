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

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-11):

**1487 tests ran, 0 failures, 17 skipped**

- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `planning_gate.evaluate_planning` on pure in-memory incomplete report dicts (advisory report, planning_evidence_verified / gameplay_verified / game_taps_enabled / actions_performed remain false, inputs not mutated, decision NO_VERIFIED_PLANNING_CANDIDATES, fail-closed TypeError on invalid inputs). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `observation_pipeline.evaluate_observations` on pure in-memory observation dicts (advisory transition report, transition_verified / tile_removals_verified / game_taps_enabled remain false, inputs not mutated, fail-closed TypeError on invalid inputs). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `snapshot_sync.synchronise_audit` on pure in-memory board and observation metadata (advisory report, game_taps_enabled remains false, inputs not mutated, fail-closed TypeError/ValueError). No private fixtures. Offline/advisory only.

- 17 tests remain skipped because private Level 39 / conveyor evidence fixtures are not in the public repository.

## Scope and limits

Offline/advisory only. No live gameplay taps, gameplay automation, or purchases are enabled. No device results or human labels have been fabricated. Android/Termux validation and human-reviewed labels remain blocked pending real evidence.
