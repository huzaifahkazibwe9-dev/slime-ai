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
- Latest: Added synthetic observation-region-occupancy advisory chain. Chains observation_pipeline.evaluate_observations to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (transition_verified, game_taps_enabled, tile_removals_verified remain false), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1644 tests.

- Latest: Added synthetic timeline-color-occupancy advisory chain. Chains conveyor_timeline.build_timeline_report to color_matcher.build_color_match_report and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (identity_verified, gameplay_taps_enabled, timestamps_known, confirmed_targets, gameplay_colour_mapping_verified remain false), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1643 tests.

- Latest: Added synthetic firing-colour-occupancy advisory chain. Chains firing_evaluator.evaluate_firing_target to colour_mapping_auditor.audit and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (no gameplay flags claimed as true), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1643 tests.

- Latest: Added synthetic color-components-topology-occupancy advisory chain. Chains color_components.find_components to color_topology.analyze_board and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms structural/advisory outputs only (gameplay_verified and game_taps_enabled remain False), cell-count consistency between components and topology, inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed boards. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1643 tests.

- Latest: Added synthetic geometry-reachability-occupancy advisory chain. Chains geometry_validation.validate_calibration to reachability_auditor.trace_lane and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (actual_firing_verified and gameplay_access_enabled remain False, lane report has no gameplay flags, occupancy provisional verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1637 tests.

(See prior commits for the full chronological baseline history.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-16):

**1644 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## Safety

- `GAME_TAPS_ENABLED` remains False in all offline paths
- No module claims `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules
