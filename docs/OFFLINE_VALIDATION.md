# Offline Validation Guide

Local verification after hardening color_components.find_components with TypeError fail-closed checks on board/row/cell types and adding one regression test: **1156 tests ran, 0 failures, 17 skipped**.

Local verification after hardening color_topology.analyze_board and region_graph.build_region_graph with TypeError fail-closed checks on board/row/cell types and adding two regression tests: **1155 tests ran, 0 failures, 17 skipped**.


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
Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-01):
- **1156 tests ran**
- 0 failures / 0 errors
- 17 skipped (private Level 39 vision, conveyor consistency, conveyor timeline, and reachability evidence fixtures are not present in the public repository)

Local verification after adding synthetic offline pipeline regression tests (planning gate incomplete evidence, orchestration evidence status, TypeError on non-dict reports, minimal GameState validity) using only in-memory data: **1155 tests ran, 0 failures, 17 skipped**.

Local verification after hardening firing_simulator.validate_board and simulate with TypeError fail-closed checks on board structure, direction, lane, colour, and ammo types and adding one regression test: **1148 tests ran, 0 failures, 17 skipped**.

Local verification after hardening planning_gate.evaluate_planning with TypeError fail-closed checks on top-level dict inputs and adding regression tests: **1145 tests ran, 0 failures, 17 skipped**.

Local verification after hardening board_loader.load_board to raise TypeError on non-path inputs for path and confidence_path (fail-closed) and adding one regression test: **1137 tests ran, 0 failures, 17 skipped**.

Local verification after hardening screenshot_ingestor.extract_board and ingest to raise TypeError on non-path inputs and non-dict calibration (fail-closed) and adding one regression test: **1136 tests ran, 0 failures, 17 skipped**.

Local verification after hardening persistent_transition.persistent_transition to raise TypeError on non-dict baseline/first/second observations (fail-closed) and adding one regression test: **1135 tests ran, 0 failures, 17 skipped**.

Local verification after hardening learner.record to raise TypeError on non-string board_hash/rule/predicted/actual/source (fail-closed) and adding one regression test: **1134 tests ran, 0 failures, 17 skipped**.

Local verification after hardening ammo_reconciliation.validate_ammo_observation to raise TypeError on non-dict observations (fail-closed) and strengthening the regression test: **1127 tests ran, 0 failures, 17 skipped**.

Local verification after hardening region_lane_mapper.map_lane_regions to raise TypeError on non-list board, non-dict graph/reachability, and non-list confidence (fail-closed) and adding four regression tests: **1120 tests ran, 0 failures, 17 skipped**.

Local verification after hardening identity_tracker.validate_observations to raise TypeError on non-list observations and non-dict shooters/positions (fail-closed) and adding three regression tests: **1112 tests ran, 0 failures, 17 skipped**.

Local verification after hardening vision_validator.audit_data to raise TypeError on non-dict data (fail-closed) and adding one regression test: **1109 tests ran, 0 failures, 17 skipped**.

Local verification after hardening geometry_validation.validate_calibration to raise TypeError on non-dict data (fail-closed) and adding four regression tests: **1107 tests ran, 0 failures, 17 skipped**.

Local verification after hardening rgb_transition_audit.audit_rgb to raise TypeError on non-dict previous/current and non-numeric threshold (fail-closed) and adding three regression tests: **1103 tests ran, 0 failures, 17 skipped**.

Local verification after hardening colour_mapping_auditor.audit to raise TypeError on non-dict board_data/shooter_data/mapping_data (fail-closed) and adding three regression tests: **1100 tests ran, 0 failures, 17 skipped**.

Local verification after hardening board_transition_auditor.audit_transition to raise TypeError on non-list boards (fail-closed) and adding three regression tests: **1097 tests ran, 0 failures, 17 skipped**.

Local verification after hardening reachability_auditor.trace_lane to raise TypeError on non-list boards and invalid first_cell sequences (fail-closed) and adding two regression tests: **1094 tests ran, 0 failures, 17 skipped**.

Local verification after hardening sequential_firing_simulator.simulate_sequence / validate_board / validate_shooter to raise TypeError on non-list boards, non-list shooters, and non-dict shooters (fail-closed) and adding three regression tests: **1086 tests ran, 0 failures, 17 skipped**.
Local verification after hardening edge_change_guard.inspect_edge_changes to raise TypeError on non-list boards and adding four regression tests: **1090 tests ran, 0 failures, 17 skipped**.

Local verification after hardening multi_batch_candidate_planner.plan_multi_batch_candidates and capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule (SimulatorConfig / callable resolver TypeError guards) and adding four regression tests: **1084 tests ran, 0 failures, 17 skipped**.

Local verification after hardening conveyor_simulator.create_simulator with TypeError guards on shooter_records/storage_occupied/config and adding four regression tests: **1077 tests ran, 0 failures, 17 skipped**.

Local verification after hardening shooter_order_planner.plan_orders with TypeError guards on board/shooters/capacity and adding three regression tests: **1073 tests ran, 0 failures, 17 skipped**.

Local verification after hardening orchestration diagnostic functions to require a GameState (TypeError on other types) and adding three regression tests: **1070 tests ran, 0 failures, 17 skipped**.

Local verification after hardening powerup_planner.evaluate_powerup_candidates and score_powerup_candidates to require a GameState (TypeError on other types) and adding two regression tests: **1067 tests ran, 0 failures, 17 skipped**.

Local verification after hardening decision_planner.plan_next_decision to require a GameState and dict-or-None evidence reports (TypeError on other types) and adding three regression tests: **1056 tests ran, 0 failures, 17 skipped**.

Local verification after hardening firing_adapter.evaluate_lane_target to require a GameState (TypeError on other types) and adding regression tests: **1058 tests ran, 0 failures, 17 skipped**.

Local verification after hardening multi_batch_planner.simulate_batch_schedule with fail-closed type checks (list-of-dicts for records/batches, non-negative int storage_occupied, bool allow_storage_reactivation, SimulatorConfig or None config) and adding seven regression tests: **1065 tests ran, 0 failures, 17 skipped**.

Prior local verification after bonded_group_simulator type hardening: 1053 tests.

Prior local verification after solver.simulate_shot type hardening: 1050 tests.

Prior local verification after firing_evaluator type hardening: 1043 tests.

Prior local verification after planner.plan_next_move type hardening: 1038 tests.

Prior local verification after accessibility_auditor type hardening: 1035 tests (baseline before this planner change).

Prior local baselines (selected):
- After command_dispatcher input hardening: 1031 tests
- After solver.simulate_shot ammunition/colour hardening: 1029 tests
- After sequential_firing_simulator lane/colour regressions: 1024 tests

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
