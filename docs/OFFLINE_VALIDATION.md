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

**1485 tests ran, 0 failures, 17 skipped**

- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `snapshot_sync.synchronise_audit` on pure in-memory board and observation metadata (advisory report, game_taps_enabled remains false, inputs not mutated, fail-closed TypeError/ValueError). No private fixtures. Offline/advisory only.

- Added `test_offline_evidence_storage_pipeline.py` chaining `evidence_coordinator.audit_transition` with `occupancy_mask.build_occupancy_mask` on pure in-memory boards (≥5x5 for EDGE_WIDTH); confirms INTERIOR_CHANGE_REQUIRES_REVIEW, transition_verified / tile_removals_verified / game_taps_enabled remain false, occupancy stays provisional, inputs not mutated, fail-closed on invalid boards. No private fixtures.
- Same module chains `storage_rule_audit.audit_storage_rules` and `conveyor_consistency_auditor.build_consistency_report`; confirms reactivation_policy UNVERIFIED_KEEP_DISABLED, live_execution_enabled / gameplay flags remain false, fail-closed on invalid inputs. No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for persistent_transition, rgb_transition_audit, region_graph, occupancy_mask, color_topology, colour_mapping_auditor, board_transition_auditor, readiness assess, edge_change_guard, and ammo_reconciliation on pure in-memory data with safety flags false.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for identity_tracker.validate_observations on pure in-memory observations (verified yield empty errors, unverified/unknown yield errors, inputs not mutated, fail-closed TypeError). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for powerups inventory and effect description on pure in-memory data (purchase_performed / game_action_performed remain false, inputs not mutated, fail-closed on invalid resources). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for firing_simulator.simulate on pure in-memory 35x35 boards (caller board not mutated, no gameplay flags, advisory only, fail-closed on invalid). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for conveyor_geometry.calculate_firing_geometry on pure in-memory screen centers (advisory geometry, game_taps_enabled false, verified_screen_position only when explicit, inputs not mutated, fail-closed on invalid pairs/segments/dimensions). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for bonded_group_simulator.simulate_bonded_group on pure in-memory GameState (advisory dry-run, safety flags false, source state unchanged by default, inputs not mutated, fail-closed on invalid state/id/consume_state). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for firing_evaluator.evaluate_firing_target on pure in-memory GameState (advisory MATCH/BLOCKED/NO_TARGET/COLOUR_UNVERIFIED, board not mutated, fail-closed on invalid state/entry_cell/direction/shooter_colour). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `evolving_board_planner.plan_evolving_board` on pure in-memory GameState (advisory beam-search plan, safety flags false, source state unchanged, blockers include conveyor schedule and dynamic accessibility notes, inputs not mutated, fail-closed on invalid state or search parameters). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule` on pure in-memory GameState (advisory capacity-aware schedule, safety flags false, source state unchanged, blockers include uncalibrated conveyor timing and dynamic accessibility notes, inputs not mutated, fail-closed on invalid state, config, or search parameters). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `multi_batch_planner.simulate_batch_schedule` on pure in-memory shooter records and batches (advisory schedule, safety flags false, inputs not mutated, fail-closed on invalid records/batches/config/storage). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `dynamic_multi_batch.simulate_dynamic_multi_batch` on pure in-memory GameState (advisory dynamic multi-batch simulation, safety flags false, source state unchanged, schedule_valid for simple valid cases, limitations noted, inputs not mutated, fail-closed on invalid state/batches/config). No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `powerup_planner.evaluate_powerup_candidates` on pure in-memory GameState and PowerUpInventory (advisory candidates, game_action_performed / purchase_performed remain false, state and inventory unchanged, candidates ranked by estimated impact, inputs not mutated, fail-closed on invalid state or inventory). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `multi_batch_candidate_planner.plan_multi_batch_candidates` on pure in-memory GameState (advisory capacity-aware multi-batch candidate search, safety flags false, source state unchanged, schedule_valid for simple accessible group cases, limitations and blockers noted, inputs not mutated, fail-closed TypeError/ValueError on invalid state or max_candidates). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `shooter_order_planner.plan_orders` on pure in-memory board and shooter dicts (advisory order search, gameplay_actions_performed remains false, inputs not mutated, fail-closed TypeError/ValueError on invalid board/shooters/capacity). No private fixtures. Offline/advisory only.
- Strengthened synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for `decision_planner.plan_next_decision` on pure in-memory GameState (advisory unified decision, gameplay_verified / game_taps_enabled / actions_performed remain false, ordinary_move_evidence_gated true, source state unchanged, inputs not mutated, fail-closed TypeError on invalid state or reports). No private fixtures. Offline/advisory only.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) for dynamic_board_simulator.simulate_dynamic_board on pure in-memory GameState (advisory dry-run, safety flags false, source state unchanged by default, region graphs rebuilt, inputs not mutated, fail-closed on invalid state/id/max_shots/consume_state). No private fixtures.
- Storage rule audit remains fail-closed and reports `UNVERIFIED_KEEP_DISABLED`.
- 17 tests remain skipped because private Level 39 / conveyor evidence fixtures are not in the public repository.

## Scope and limits

Offline/advisory only. No live gameplay taps, gameplay automation, or purchases are enabled. No device results or human labels have been fabricated. Android/Termux validation and human-reviewed labels remain blocked pending real evidence.
