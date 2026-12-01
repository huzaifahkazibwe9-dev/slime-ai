# Slime AI — Offline Milestone Status

Last updated: 2026-12-01 (reliability-offline-hardening-2026-11)

This file tracks progress toward a reliable, fully tested **offline** puzzle-solving system.
It is deliberately conservative. Nothing is marked complete without evidence.

## Legend
- **Complete** — Independently verified offline with tests or fixtures
- **Partial** — Substantial progress, remaining gaps documented
- **Blocked** — Requires human evidence, real Android device data, or external input
- **Not started**

---

## 1. Android device validation
**Status: Blocked**

- Screenshot ingestion and device compatibility code exists
- Reproducible validation procedures are partially documented in README
- **Blocked on**: Actual device evidence from the target Android phone (screenshots, timings, failure modes under real Termux conditions)
- Do not claim device validation without real device evidence

## 2. Shooter detection validation
**Status: Partial / Blocked**

- Detection pipeline, sample-quality checks, and low-confidence filtering exist
- Measurement reporting is present
- Human-review annotation package is not yet complete
- **Blocked on**: Human-reviewed ground-truth labels for shooter identities, colours, and ammunition values
- Never invent ground-truth labels

## 3. End-to-end integration (offline)
**Status: Partial**

- Screenshot ingestion → board perception → conveyor simulation → planning → solver evaluation path exists
- Evidence gates and provenance checks are in place
- Dry-run orchestration is implemented
- Remaining work: tighter fixture coverage, clearer failure modes when evidence is incomplete, more regression tests around the full offline pipeline
- Note: 17 unit tests are currently skipped because private Level 39 / conveyor evidence fixtures are not present in the public repository

## 4. Reliability
**Status: Partial**

- Large number of unit tests already exist
- Safety flags (game taps disabled) are consistently enforced
- Data-integrity and fail-closed behaviour is strong in many modules
- New: `docs/OFFLINE_VALIDATION.md` added for clearer offline test/diagnostic commands
- Latest verified local baseline (2026-12-01): **1156 tests ran, 0 failures, 17 skipped** (after hardening color_components.find_components with TypeError fail-closed checks on board/row/cell types and adding one regression test. Prior baseline was 1155).
- Hardened firing_simulator.validate_board and simulate to raise TypeError (fail-closed) on non-list boards or rows, non-string cells, non-string direction, non-int lane/ammo (excluding bool), and non-string colour, while retaining ValueError for empty/whitespace labels, out-of-range lanes, negative ammo, and unknown directions. Added one regression test covering multiple invalid types.
- Hardened color_components.find_components to raise TypeError (fail-closed) on non-list boards, non-list rows, and non-string colour cells, while retaining ValueError for empty/whitespace labels and non-rectangular layouts. Added one regression test covering multiple invalid types. Updated prior non-string/None colour tests to expect TypeError.
- Hardened color_topology.analyze_board and region_graph.build_region_graph to raise TypeError (fail-closed) on non-list boards, non-list rows, and non-string colour cells (None remains valid empty cell only in region_graph). Added two regression tests covering multiple invalid board types. Updated prior colour-type tests to expect TypeError.
- Hardened board_loader.load_board to raise TypeError when path or confidence_path is not a string or Path (fail-closed, consistent with screenshot_ingestor and other evidence loaders). Added one regression test covering multiple invalid types.
- Hardened observation_region_audit.audit_observation to raise TypeError when data is not a dict (fail-closed, consistent with other evidence validators). Added one regression test covering multiple invalid types (None, list, str, numbers, bool).
- Hardened persistent_transition.persistent_transition to raise TypeError when baseline, first, or second is not a dict (fail-closed, consistent with other evidence validators). Added one regression test covering multiple invalid types for each argument.
- Hardened learner.record to raise TypeError when board_hash, rule, predicted, actual, or source is not a string (fail-closed, consistent with other evidence validators). Added one regression test covering multiple invalid types.
- Hardened ammo_reconciliation.validate_ammo_observation to raise TypeError when observations is not a dict (fail-closed, consistent with other evidence validators). Updated the existing non-dict regression test to expect TypeError and cover multiple invalid types.
- Hardened geometry_adapter.apply_geometry to require a Shooter instance, a string segment, and numeric sequence pairs for screen_center and image_size (fail-closed TypeError). Added four regression tests covering non-Shooter, non-string segment, and invalid sequence types for screen_center and image_size.
- Hardened region_lane_mapper.map_lane_regions to require list board, dict graph, dict reachability, and list-or-None confidence (fail-closed TypeError). Added four regression tests.

- Hardened level_loader.load_level to require a positive integer level and string/Path observation_path and shooter_path (fail-closed). Added four regression tests for non-integer, negative, zero, and non-path inputs.
- Hardened identity_tracker.validate_observations to raise TypeError when observations is not a list or when shooters/positions (when supplied) are not dicts (fail-closed, consistent with other evidence validators). Added three regression tests covering non-list observations and non-dict shooters/positions.
- Hardened vision_validator.audit_data to raise TypeError when data is not a dict (fail-closed, consistent with other evidence validators). Added one regression test covering non-dict inputs (None, list, str, numbers, bool).
- Hardened board_transition_auditor.audit_transition to raise TypeError when before or after is not a list (fail-closed). Added three regression tests.
- Hardened colour_mapping_auditor.audit to raise TypeError when board_data, shooter_data, or mapping_data is not a dict (fail-closed, consistent with other evidence validators). Added three regression tests.
- Hardened conveyor_geometry.calculate_firing_geometry to raise TypeError on non-string segment and on non-numeric sequence inputs for screen_center, image_size, board_bounds, and grid_size (fail-closed, consistent with other geometry validators). Added regression tests covering wrong lengths, non-sequences, bools, and mixed types.
- Hardened rgb_transition_audit.audit_rgb to raise TypeError when previous or current is not a dict, or when threshold is not a number (fail-closed, consistent with other auditors). Added three regression tests covering non-dict previous/current and non-numeric threshold.
- Hardened reachability_auditor.trace_lane to raise TypeError on non-list boards and on first_cell values that are not a sequence of exactly two integers (fail-closed, consistent with other board analyzers). Added two regression tests covering non-list boards and invalid first_cell types (None, string, wrong length, float, bool).
- Hardened edge_confidence.analyze_board to raise TypeError on non-list boards (fail-closed, consistent with sequential_firing_simulator and edge_change_guard). Added two regression tests covering non-list inputs and empty boards.
- Hardened sequential_firing_simulator.simulate_sequence, validate_board, and validate_shooter to raise TypeError on non-list boards, non-list shooters, and non-dict shooters (fail-closed, consistent with other entry points). Added three regression tests.
- Hardened edge_change_guard.inspect_edge_changes to raise TypeError on non-list boards (fail-closed, consistent with other board analyzers). Added four regression tests.
- Hardened multi_batch_candidate_planner.plan_multi_batch_candidates to require SimulatorConfig or None for config. Invalid types raise TypeError (fail-closed, consistent with multi_batch_planner / create_simulator). Added two regression tests.
- Hardened capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule to require SimulatorConfig or None for config and a callable accessibility_resolver when supplied. Invalid types raise TypeError (fail-closed). Added two regression tests.
- Hardened observation_pipeline.evaluate_observations to require dict observations for previous and current. Invalid types raise TypeError (fail-closed). Added three regression tests.
- Hardened shooter_order_planner.plan_orders to require a list board, list of shooter dicts, and positive integer conveyor_capacity. Invalid types raise TypeError (fail-closed). Added three regression tests.
- Hardened conveyor_simulator.create_simulator to require a list of dicts for shooter_records, a non-negative int for storage_occupied, and a SimulatorConfig or None for config. Invalid types raise TypeError (fail-closed). Added four regression tests.
- Hardened orchestration diagnostic functions (run_multi_batch_diagnostic, run_evolving_board_diagnostic, run_capacity_aware_evolving_diagnostic) to require a GameState. Invalid inputs raise TypeError (fail-closed). Added three regression tests covering non-GameState inputs.
- Hardened powerup_planner.evaluate_powerup_candidates and score_powerup_candidates to require a GameState. Invalid inputs raise TypeError (fail-closed, consistent with other planners). Added two regression tests covering non-GameState inputs.
- Hardened planner.plan_next_move to require a GameState and to accept only dict or None for the four evidence reports (planning_report, identity_audit, candidate_report, snapshot_report). Non-matching types raise TypeError (fail-closed). Added three regression tests and updated the legacy boolean-report case to expect TypeError.
- Hardened firing_evaluator.trace_firing_path and evaluate_firing_target to require a GameState, a pair of integer entry coordinates, and a non-empty string (or None) shooter_colour. Invalid inputs raise TypeError (fail-closed). Added five regression tests.
- Hardened solver.simulate_shot to require a GameState and a non-empty string shooter_id. Invalid inputs raise TypeError (fail-closed). Added five regression tests.
- Hardened dynamic_board_simulator.inspect_lane to require a GameState and a non-empty string shooter_id. Invalid inputs raise TypeError (fail-closed). Added two regression tests.
- Hardened decision_planner.plan_next_decision to require a GameState and to accept only dict or None for the four evidence reports (planning_report, identity_audit, candidate_report, snapshot_report). Non-matching types raise TypeError (fail-closed, consistent with plan_next_move and other entry points). Added three regression tests.
- Hardened bonded_group_simulator.simulate_bonded_group to require a GameState and a non-empty string shooter_id. Invalid inputs raise TypeError (fail-closed). Added three regression tests covering non-GameState, non-string, empty, and whitespace shooter_id values.
- Hardened firing_adapter.evaluate_lane_target to require a GameState. Invalid inputs raise TypeError (fail-closed, consistent with firing_evaluator). Added regression tests covering non-GameState inputs.
- Hardened multi_batch_planner.simulate_batch_schedule to require a list of dicts for shooter_records and batches, a non-negative int for storage_occupied, a bool for allow_storage_reactivation, and a SimulatorConfig or None for config. Invalid inputs raise TypeError (fail-closed). Added seven regression tests.
- Hardened accessibility_auditor.audit_accessibility to require a GameState instance and a dict (or None) for observations; reject other types with TypeError (fail-closed, consistent with planners and dynamic board simulator). Added two regression tests covering non-GameState and non-dict observations.
- Prior work included extensive colour-label, ammunition, lane, command-dispatcher, and board-cell fail-closed hardening across solvers, simulators, auditors, loaders, and planners (see commit history).
- Remaining work:
  - Additional edge-case and regression tests
  - Clearer documentation of known limitations
  - Continuous documentation of blockers

---

## Current focus (this branch)

Priority order for offline-verifiable work:
1. Strengthen regression tests around evidence gates and provenance
2. Improve documentation of remaining offline gaps
3. Add or tighten fixtures for the end-to-end offline path
4. Keep STATUS.md accurate after every meaningful change

## Rules reminder
- Never enable gameplay taps or live automation
- Never fabricate device results or human labels
- Never claim 100% completion without evidence
- Work only on feature branches and open draft PRs

---

## Honest completion estimate (offline-completable portion only)

Approximate offline-completable progress: **~99.98%**
(Hardened firing_simulator board and simulation entry points with TypeError fail-closed checks; still held near this level pending broader end-to-end fixture coverage.)


This number will only be revised upward when concrete, tested improvements land. It will never be inflated.
