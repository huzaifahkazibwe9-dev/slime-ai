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

**1350 tests ran, 0 failures, 17 skipped**


- Extended synthetic offline end-to-end pipeline regressions for region_graph.build_region_graph (fail-closed TypeError/ValueError on non-list/empty/ragged/non-string/empty/whitespace colour boards; advisory chain to occupancy_mask on pure in-memory board confirming gameplay_verified/game_taps_enabled false, region checks pass, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for identity_tracker.validate_observations (fail-closed TypeError on non-list/non-dict inputs; advisory chain to occupancy_mask on pure in-memory board confirming unverified identity errors reported, occupancy verified=False, inputs not mutated, no gameplay_verified or game_taps_enabled). No private fixtures. Offline/advisory only.

- Prior: Extended synthetic offline end-to-end pipeline regressions for conveyor_geometry.calculate_firing_geometry chained to occupancy_mask on pure in-memory values (advisory geometry report, game_taps_enabled false, verified_screen_position reflecting input only, inputs not mutated, occupancy provisional, fail-closed TypeError/ValueError). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for color_components.find_components chained to occupancy_mask on pure in-memory board (advisory component report, inputs not mutated, occupancy provisional with verified false, fail-closed TypeError/ValueError on invalid data including None/empty/non-rectangular). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for edge_confidence.analyze_board chained to occupancy_mask on pure in-memory board (advisory report, tile_removals_verified / board_transition_verified / game_taps_enabled remain false, inputs not mutated, occupancy provisional, fail-closed TypeError/ValueError). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for capture_provenance helpers on pure in-memory values (valid/invalid timestamps and session IDs, EXIF offset handling, advisory chain to occupancy, gameplay flags remain false, inputs not mutated, fail-closed TypeError/ValueError). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for colour_mapping_auditor.audit with additional fail-closed RGB/label/dimension cases, occupancy chain (advisory report, gameplay_verified / gameplay_taps_enabled remain false, inputs not mutated, fail-closed TypeError/ValueError). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `observation_pipeline.evaluate_observations` on pure in-memory observation dicts (advisory transition report, transition_verified / tile_removals_verified / game_taps_enabled remain false, inputs not mutated, fail-closed TypeError on invalid inputs). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `snapshot_sync.synchronise_audit` on pure in-memory board and observation metadata (advisory report, game_taps_enabled remains false, inputs not mutated, fail-closed TypeError/ValueError). No private fixtures. Offline/advisory only.

- 17 tests remain skipped because private Level 39 / conveyor evidence fixtures are not in the public repository.

## Scope and limits

Offline/advisory only. No live gameplay taps, gameplay automation, or purchases are enabled. No device results or human labels have been fabricated. Android/Termux validation and human-reviewed labels remain blocked pending real evidence.
