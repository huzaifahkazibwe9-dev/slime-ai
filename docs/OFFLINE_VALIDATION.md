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

- Latest: Added synthetic firing-region-occupancy advisory chain. Chains firing_simulator.simulate to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulate uses private copy (original board unchanged), regions are structural only (no verification flags), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1652 tests.

- Latest: Added synthetic powerups-resource-transition advisory chain. Chains powerups.PowerUpInventory.purchase_plan / describe_power_up_use to resource_manager.ResourceManager mode control (ANALYSE/PLAY blocked) and board_transition_auditor.audit_transition on pure in-memory synthetic data. Confirms purchase/use advisory only (purchase_performed and game_action_performed remain False), PLAY mode PermissionError, transition report advisory (valid with one removal, no gameplay flags claimed), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError/PermissionError on malformed or disallowed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1650 tests.
- Latest: Added synthetic board-transition-resource-occupancy advisory chain. Chains board_transition_auditor.audit_transition to resource_manager.ResourceManager mode control (ANALYSE/PLAY blocked) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms transition report advisory (valid with one removal, no gameplay flags claimed), PLAY mode PermissionError, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1650 tests.

- Latest: Added synthetic ammo-resource-occupancy advisory chain. Chains ammo_reconciliation.reconcile_simulated_ammo to resource_manager.ResourceManager mode control (ANALYSE/PLAY blocked) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms ammo status advisory only, PLAY mode PermissionError, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1650 tests.

- Latest: Added synthetic ammo-conservation-occupancy advisory chain. Chains ammo_reconciliation.reconcile_simulated_ammo (and validate_ammo_observation) to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms conservation status is advisory only (no gameplay claims), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs to validators. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1647 tests.

- Latest: Added synthetic conveyor-tick-occupancy advisory chain. Chains conveyor_simulator.create_simulator / select_group / tick / report to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulator advances only as expected for the synthetic tick, occupancy provisional (verified=False), inputs not mutated beyond the simulator's own state, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1647 tests.

- Latest: Added synthetic solver-region-occupancy advisory chain. Chains solver.simulate_shot to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulation mutates only as expected for the shot, regions structural, occupancy provisional (verified=False), inputs not mutated beyond the shot, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1645 tests.

- Latest: Added synthetic observation-region-occupancy advisory chain. Chains observation_pipeline.evaluate_observations to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms advisory/structural outputs only (transition_verified, game_taps_enabled, tile_removals_verified remain false), inputs not mutated, occupancy provisional (verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1644 tests.

(See prior commits for the full chronological baseline history.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-16):

**1652 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## Safety

- `GAME_TAPS_ENABLED` remains False in all offline paths
- No module claims `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules
