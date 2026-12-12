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

**1490 tests ran, 0 failures, 17 skipped**

- Extended synthetic offline end-to-end pipeline regressions for firing_simulator.simulate (fail-closed TypeError/ValueError on non-list board, invalid direction/lane/ammo/colour; advisory chain to occupancy_mask on pure in-memory synthetic data; original board unchanged, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for solver.simulate_shot (fail-closed TypeError on non-GameState and invalid shooter_id including bool/empty; advisory chain to occupancy_mask on pure in-memory synthetic data; safety flags remain false). No private fixtures. Offline/advisory only.

## Safety invariants verified offline

- `game_taps_enabled` remains false across synthetic and unit paths
- Modules that emit advisory reports do not claim `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError behaviour is exercised for malformed inputs in key modules before any filesystem or network access
