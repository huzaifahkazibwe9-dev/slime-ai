# Slime AI — Offline Milestone Status

Last updated: 2026-12-12 (reliability-offline-hardening-2026-11; extended synthetic offline end-to-end pipeline with capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule advisory chain to occupancy_mask; verified 1482-test baseline)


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

- Screenshot ingestion to board perception to conveyor simulation to planning to solver evaluation path exists
- Evidence gates and provenance checks are in place
- Dry-run orchestration is implemented
- Remaining work: tighter fixture coverage, clearer failure modes when evidence is incomplete, more regression tests around the full offline pipeline
- Note: 17 unit tests are currently skipped because private Level 39 / conveyor evidence fixtures are not present in the public repository

## 4. Reliability
**Status: Partial**

- Large number of unit tests already exist
- Safety flags (game taps disabled) are consistently enforced
- Data-integrity and fail-closed behaviour is strong in many modules
- docs/OFFLINE_VALIDATION.md documents offline test/diagnostic commands
- Latest: Extended synthetic offline end-to-end pipeline regressions for evolving_board_planner.plan_evolving_board (fail-closed TypeError/ValueError on non-GameState, non-positive max_nodes/beam_width, non-callable resolver; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled false, source_state_unchanged True, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Latest: Extended synthetic offline end-to-end pipeline regressions for capacity_aware_evolving_planner.plan_capacity_aware_evolving_schedule (fail-closed TypeError/ValueError on non-GameState, non-positive max_nodes/beam_width, non-callable resolver, invalid config/board_plan; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled false, source_state_unchanged True, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for sequential_firing_simulator.simulate_sequence (fail-closed TypeError/ValueError on non-list boards/shooters, empty boards, invalid direction/lane/colour/ammo; advisory chain to occupancy_mask on pure in-memory synthetic board confirming gameplay_actions_performed false, original board unchanged, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for multi_batch_planner.simulate_batch_schedule (fail-closed TypeError on non-list records/batches, negative storage, non-bool reactivation, non-SimulatorConfig; advisory chain to occupancy_mask on pure in-memory synthetic records confirming schedule_valid/live_execution_allowed/gameplay_actions_performed/live_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for multi_batch_candidate_planner.plan_multi_batch_candidates (fail-closed TypeError/ValueError on non-GameState, non-positive max_candidates, non-SimulatorConfig; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for persistent_transition (fail-closed TypeError/ValueError on non-dict observations, incompatible calibration, invalid RGB; advisory chain to occupancy_mask confirming tile_removals_verified/board_transition_verified/game_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for board_transition_auditor.audit_transition (fail-closed TypeError/ValueError on non-list boards, empty/mismatched rows, non-list rows, non-rectangular, invalid cell types, empty/whitespace cells; advisory chain to occupancy_mask confirming valid transition on pure synthetic boards, inputs not mutated, occupancy verified=False, no gameplay flags). No private fixtures. Offline/advisory only.
- Latest: Extended synthetic offline end-to-end pipeline regressions for multi_batch_candidate_planner.plan_multi_batch_candidates (fail-closed TypeError/ValueError on non-GameState, non-positive max_candidates, non-SimulatorConfig; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming evidence_verified/live_execution_allowed/gameplay_actions_performed/game_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for persistent_transition (fail-closed TypeError/ValueError on non-dict observations, incompatible calibration, invalid RGB; advisory chain to occupancy_mask confirming tile_removals_verified/board_transition_verified/game_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for colour_mapping_auditor.audit (fail-closed TypeError/ValueError/IndexError on invalid dict inputs, non-finite RGB, empty rankings; advisory chain to occupancy_mask confirming gameplay_verified/gameplay_taps_enabled false, results unverified, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for region_lane_mapper.map_lane_regions (fail-closed TypeError/ValueError on invalid board/graph/reachability including non-list, missing grids, bad cell coordinates; advisory chain to occupancy_mask confirming gameplay_verified/game_taps_enabled/planning_authorized false, checks pass, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for edge_change_guard.inspect_edge_changes (fail-closed TypeError/ValueError on non-list/empty/ragged/non-string/empty/whitespace/mismatched boards; advisory chain to occupancy_mask on pure in-memory boards confirming board_transition_verified and game_taps_enabled remain false, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for region_graph.build_region_graph (fail-closed TypeError/ValueError on invalid boards including non-list, empty, ragged, non-string/empty/whitespace colours; advisory chain to occupancy_mask confirming gameplay_verified/game_taps_enabled false, region checks pass, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for identity_tracker.validate_observations (fail-closed TypeError on non-list/non-dict inputs; advisory chain to occupancy_mask on pure in-memory board confirming unverified identity errors reported, occupancy verified=False, inputs not mutated, no gameplay_verified or game_taps_enabled). No private fixtures. Offline/advisory only.

- Prior work on this branch includes extensive synthetic fail-closed and safety regressions across planners, auditors, vision, colour mapping, occupancy, board transitions, ammo reconciliation, annotation validation, geometry, reachability, GameState, evidence_coordinator, and many other modules (in-memory only; no private fixtures)

- Latest verified local baseline (2026-12-12): **1482 tests ran, 0 failures, 17 skipped** (python -m unittest discover; after adding evolving_board_planner.plan_evolving_board advisory chain to occupancy_mask)

## 5. Documentation
**Status: Partial**

- STATUS.md, OFFLINE_VALIDATION.md, and FINAL_COMPLETION_CHECKLIST.md kept current with the 1477-test baseline

- Remaining gaps and blocked items are explicitly listed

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
