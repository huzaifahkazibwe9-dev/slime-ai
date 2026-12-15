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

# Full unit suite (expected: 0 failures; some tests skipped without private fixtures)
python -m unittest discover
```

## Current verified baseline
- Latest: Extended synthetic offline end-to-end pipeline regressions for power-up inventory and description edge cases. Confirms can_afford returns None for unobserved/unknown, purchase_plan advisory rejections for unknown/insufficient/invalid states, describe_power_up_use rejects missing/zero/negative/bool slots, missing board circle, missing colour, whitespace/unknown names; bool gold rejected; planning never mutates inventory or claims purchase/action; advisory chain to occupancy_mask confirming provisional occupancy, source not mutated, GAME_TAPS_ENABLED remains False. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1603 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for ResourceManager mode transitions. Confirms case-insensitive ANALYSE/LEARN, PLAY blocked while taps disabled, pause blocks all can_process, PAUSED exit only via resume/stop to IDLE, empty/whitespace mode rejection, unknown tasks return False; status never claims taps/background/timer; advisory chain to occupancy_mask confirming provisional occupancy, source not mutated, GAME_TAPS_ENABLED remains False. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1600 tests.

- Latest: Extended synthetic offline end-to-end pipeline regressions for occupancy_mask.build_occupancy_mask. Confirms provisional occupancy result (verified remains False), fail-closed TypeError/ValueError on nested non-lists, non-string cells (list/dict/bool/float), whitespace variants; single-cell and all-None edges; large synthetic board; source board not mutated; GAME_TAPS_ENABLED remains False. No private fixtures. Offline/advisory only. Updates baseline to 1599 tests.

(See prior commits for the full chronological baseline history.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-15):

**1603 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## Safety

- `GAME_TAPS_ENABLED` remains False in all offline paths
- No module claims `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules
