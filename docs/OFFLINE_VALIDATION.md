
# Offline Validation Guide

This document describes the supported offline validation path for Slime AI.
It does **not** claim device validation or gameplay verification.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt` (`Pillow`, `numpy`)
- No live game interaction is performed by any command below

## Quick offline checks
- Latest: Added synthetic storage-readiness-occupancy advisory chain. Chains storage_rule_audit.audit_storage_rules to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms storage rule audit remains advisory (live_execution_enabled and gameplay_rule_verified remain false, reactivation_policy UNVERIFIED_KEEP_DISABLED), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1675 tests.

- Latest: Added synthetic ammo-readiness-occupancy advisory chain. Chains ammo_reconciliation.validate_ammo_observation / reconcile_simulated_ammo to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms ammo observation remains advisory (verified only with explicit user confirmation, never upgrades to gameplay), reconciliation returns status dict (does not imply verified play), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1673 tests.

- Latest: Added synthetic conveyor-readiness-occupancy advisory chain. Chains conveyor_simulator.create_simulator / report to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms conveyor simulation remains advisory (simulation_only true, live_actions_performed and live_taps_enabled false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1673 tests.

- Latest: Added synthetic powerup-sequential-readiness-occupancy advisory chain. Chains powerup_planner.evaluate_powerup_candidates to sequential_firing_simulator.simulate_sequence to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms power-up evaluation remains advisory (game_action_performed false, state and inventory unchanged), sequential simulation uses private copy (original board unchanged), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs (with invalid inventory returning an advisory invalid-state dict). Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1669 tests.

- Latest: Added synthetic powerup-readiness-occupancy advisory chain. Chains powerup_planner.evaluate_powerup_candidates to readiness_coordinator.assess (using a derived incomplete advisory dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms power-up evaluation remains advisory (game_action_performed false, state and inventory unchanged), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1667 tests.

- Latest: Added synthetic sequential-firing-readiness-occupancy advisory chain. Chains sequential_firing_simulator.simulate_sequence to readiness_coordinator.assess (using a derived incomplete firing dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulation uses private copy (original board unchanged), report is advisory, readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1667 tests.

- Latest: Added synthetic evidence-transition-readiness-occupancy advisory chain. Chains evidence_coordinator.audit_transition to readiness_coordinator.assess (using the transition report as the audit dict) and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms transition report remains advisory (transition_verified / tile_removals_verified / game_taps_enabled false), readiness assessment stays diagnostic-only (game_taps_enabled and autonomous_play_ready false, diagnostic_ready true), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1663 tests.

```bash
# Syntax check of deployment scripts
bash -n build_pipeline.sh deploy_termux.sh

# Compile all Python modules
python -m compileall -q .

# Full unit suite (expected: 0 failures; some tests skipped without private fixtures)
python -m unittest discover
```

## Current verified baseline
- Latest: Added synthetic annotation-planning-occupancy advisory chain. Chains annotation_validator.validate_annotation to planning_gate.evaluate_planning and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms valid synthetic annotation is accepted but remains advisory (does not unlock planning or gameplay), planning result stays evidence-gated with zero eligible candidates and all safety flags false, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1660 tests.


- Latest: Added synthetic decision-region-occupancy advisory chain. Chains decision_planner.plan_next_decision to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms decision report is advisory only (gameplay_verified / game_taps_enabled / actions_performed remain False), regions are structural only, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1660 tests.

- Latest: Added synthetic geometry-validation-occupancy advisory chain. Chains geometry_validation.validate_calibration to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms incomplete calibration raises ValueError (not user-confirmed), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1658 tests.

- Latest: Added synthetic orchestration-occupancy advisory chain. Chains orchestration.evidence_status to occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms evidence_gate_passed remains False on incomplete reports, occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1657 tests.

- Latest: Added synthetic sequential-firing-region-occupancy advisory chain. Chains sequential_firing_simulator.simulate_sequence to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulate_sequence uses private copy (original board unchanged), regions are structural only (no verification flags), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1656 tests.

- Latest: Added synthetic edge-reachability-confidence-occupancy advisory chain. Chains edge_confidence.analyze_board to reachability_confidence.observation_confidence / annotate_report and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms edge report advisory (game_taps_enabled / tile_removals_verified / board_transition_verified false), observation_confidence structural only (boundary requires_confirmation, interior provisional; never confirmed from screenshots), annotate_report advisory (gameplay_verified and confidence_verification_enabled remain False), occupancy provisional (verified=False), board not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1654 tests.

- Latest: Added synthetic firing-region-occupancy advisory chain. Chains firing_simulator.simulate to region_detector.find_connected_regions and occupancy_mask.build_occupancy_mask on pure in-memory synthetic data. Confirms simulate uses private copy (original board unchanged), regions are structural only (no verification flags), occupancy provisional (verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError on malformed inputs. Pure in-memory synthetic data only. No private fixtures. Offline/advisory only. Updates baseline to 1652 tests.

(See prior commits for the full chronological baseline history.)

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-17):

**1675 tests ran, 0 failures, 17 skipped**

The 17 skipped tests require private Level 39 / conveyor evidence fixtures that are not present in the public repository.

## Safety

- `GAME_TAPS_ENABLED` remains False in all offline paths
- No module claims `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules
