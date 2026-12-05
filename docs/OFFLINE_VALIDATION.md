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

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-05):
- **1261 tests ran** (after adding synthetic offline pipeline regression for board_loader.load_board confirming TypeError on non-path inputs, TypeError/ValueError on malformed vision or confidence payloads, and an advisory result with safety flags false for a minimal valid synthetic 2x2 board (no private fixtures or gameplay taps); prior synthetic offline pipeline regression for calibrate_shooter_panel.create_preview confirming TypeError on non-integer step/max_width (including bool) and non-path-like source/output, ValueError on too-small values, and a valid preview metadata result for a minimal synthetic image (no private fixtures or gameplay taps); prior synthetic offline pipeline regression for learner.Learner.record confirming TypeError on non-string inputs, ValueError on invalid source, and a success integer for a valid synthetic test-source call (safety flags unaffected); prior synthetic offline pipeline regression for level_loader.load_level confirming TypeError on non-int level and non-path-like observation/shooter paths, ValueError on non-positive level, without requiring private fixtures; prior synthetic offline pipeline regression for evidence_coordinator
- 0 failures / 0 errors
- 17 skipped (private Level 39 vision, conveyor consistency, conveyor timeline, and reachability evidence fixtures are not present in the public repository)

This baseline follows successive TypeError fail-closed hardenings and the addition of synthetic end-to-end regressions (most recently hardening of screenshot_observation_loader._require_grid / load_observed_level with TypeError on non-dict / non-list / non-string colour / non-list RGB plus synthetic offline pipeline regression; prior synthetic offline pipeline regression for capture_provenance.parse_aware_capture_timestamp and validate_capture_session_id confirming TypeError on non-string inputs, ValueError on invalid content, and acceptance of valid synthetic timestamps and session IDs; prior synthetic offline pipeline regression for color_components.find_components confirming TypeError/ValueError on invalid boards and an advisory component result for a minimal valid synthetic board; prior synthetic offline pipeline regression for observation_region_audit.audit_observation confirming TypeError on non-dict inputs and an advisory report with safety flags false for a minimal valid synthetic observation; prior synthetic offline pipeline regression for command_dispatcher.send_command confirming TypeError on non-string commands, rejection of empty/unknown/TAP, and that TAP_ENABLED remains false; prior synthetic offline pipeline regression for firing_adapter.evaluate_lane_target (TypeError on non-GameState, non-str direction, non-int lane including bool; ValueError on unknown direction or out-of-range lane; advisory result with safety flags false for valid synthetic data); prior synthetic offline pipeline regression for firing_simulator.validate_board and simulate confirming TypeError on non-list boards/rows, non-string cells, non-string direction, non-int lane/ammo and non-string colour, ValueError on wrong dimensions/empty colour/unknown direction/out-of-range, and an advisory simulation result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for bonded_group_simulator.simulate_bonded_group confirming TypeError on non-GameState, non-str/empty shooter_id and non-bool consume_state, ValueError on unknown shooter, and an advisory result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for dynamic_board_simulator.simulate_dynamic_board confirming TypeError on non-GameState and non-bool consume_state, ValueError on unknown shooter or invalid max_shots, and an advisory result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for execution_engine.run_dry_simulation confirming TypeError on non-GameState and ValueError on invalid max_candidates, plus an advisory result with live_execution_allowed and gameplay_actions_performed false for valid synthetic data; prior synthetic offline pipeline regression for decision_planner.plan_next_decision confirming TypeError on non-GameState and non-dict reports and an advisory result with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for snapshot_sync.synchronise_audit confirming TypeError on non-dict board/observations and an advisory report with game_taps_enabled false for valid synthetic data; prior synthetic offline pipeline regression for multi_batch_candidate_planner.plan_multi_batch_candidates confirming TypeError on non-GameState and non-SimulatorConfig and ValueError on invalid max_candidates, plus an advisory report with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for shooter_order_planner.plan_orders confirming TypeError on invalid inputs and an advisory result with gameplay_actions_performed false for valid synthetic data; prior synthetic offline pipeline regression for sequential_firing_simulator.validate_board / validate_shooter / simulate_sequence confirming TypeError/ValueError on invalid inputs and an advisory result with gameplay_actions_performed false for valid synthetic data; prior synthetic offline pipeline regression for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for multi_batch_planner.simulate_batch_schedule confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data; prior synthetic offline pipeline regression for dynamic_multi_batch.simulate_dynamic_multi_batch confirming TypeError on invalid inputs and an advisory report with safety flags false for valid synthetic data; prior empty/whitespace colour label rejection in occupancy_mask.build_occupancy_mask plus regression; prior synthetic offline pipeline regression for storage_rule_audit.audit_storage_rules confirming an advisory report with safety flags false for the current implementation; plus prior synthetic offline pipeline regression for colour_mapping_auditor.audit confirming TypeError on non-dict inputs and an advisory report with safety flags false for valid synthetic data; plus prior synthetic offline pipeline regression for accessibility_utils.normalize_accessible_ids confirming TypeError on string/bytes/dict/non-iterable inputs and a set for valid synthetic data; plus prior synthetic offline pipeline regression for conveyor_identity_matcher validation functions confirming TypeError on non-list observations / non-dict visual and bad expected_positions, with valid synthetic data returning empty error lists; prior synthetic offline pipeline regression for rgb_transition_audit.audit_rgb confirming TypeError on non-dict observations / bool threshold and ValueError on mismatched metadata or invalid/non-rectangular RGB grids, with a valid advisory report keeping safety flags false; prior synthetic offline pipeline regression for geometry_validation.validate_calibration confirming TypeError/ValueError on invalid structure and a valid advisory report keeping safety flags false; prior synthetic offline pipeline regression for conveyor_geometry.calculate_firing_geometry confirming TypeError on non-sequence/non-numeric/bool inputs and ValueError on unknown segment or non-positive dimensions, with a valid advisory geometry result keeping safety flags false; prior hardening of screenshot_diff.colour_difference to raise TypeError on non-sequence/non-numeric/bool channels and ValueError on wrong length or non-finite values, matching other RGB helpers, with updated dedicated and synthetic offline regressions; prior hardening of board_transition_auditor.audit_transition to raise TypeError on non-list rows and non-string non-None cells and ValueError on empty/non-rectangular/empty-string cases, plus synthetic offline pipeline coverage; prior hardening of screenshot_ingestor.classify_rgb with TypeError/ValueError fail-closed checks matching vision.classify_rgb / vision_validator.classify_rgb plus synthetic offline pipeline coverage, plus prior hardening of vision_validator.classify_rgb with TypeError/ValueError fail-closed checks plus synthetic offline pipeline coverage, plus prior synthetic offline pipeline fail-closed coverage for annotation_validator.validate_annotation TypeError cases, plus prior firing_observation.validate_observation TypeError cases, plus prior color_matcher.rgb_distance TypeError/ValueError cases, plus prior geometry_adapter.apply_geometry and conveyor_simulator.create_simulator TypeError/ValueError cases, plus prior accessibility_auditor.audit_accessibility TypeError on non-GameState and non-dict observations, plus prior correction of synthetic offline pipeline assertion mismatches for color_topology empty-string ValueError, occupancy_mask empty-board ValueError consistency, and return-structure checks for edge_confidence, observation_confidence, region_graph, and build_observation_confidence, plus prior observation_pipeline.evaluate_observations TypeError / rejected-report coverage for non-dict observations and invalid boards, plus prior reachability_auditor.trace_lane TypeError coverage for non-list rows, plus sequential_firing_simulator.validate_board TypeError coverage for non-list rows and region_lane_mapper.build_observation_confidence TypeError coverage for non-list boards/rows and non-string cells (empty/whitespace remain ValueError), plus prior occupancy_mask.build_occupancy_mask, reachability_confidence.observation_confidence, edge_confidence.analyze_board, evidence_coordinator.audit_transition, color_topology.analyze_board, region_graph.build_region_graph and identity_tracker checks; prior edge_change_guard remains). All safety flags remain disabled.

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
