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

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-13):
- Extended synthetic offline end-to-end pipeline regressions for planning_gate.evaluate_planning (fail-closed TypeError/ValueError on non-dict report, non-dict candidate_report or conveyor_calibration; advisory chain to occupancy_mask on pure in-memory synthetic report confirming gameplay_verified/game_taps_enabled/actions_performed remain False, planning_evidence_verified False on incomplete evidence, inputs not mutated, occupancy provisional). No private fixtures. Offline/advisory only.

Prior: colour_mapping_auditor.audit advisory chain.

**1503 tests ran, 0 failures, 17 skipped**

- Extended synthetic offline end-to-end pipeline regressions for resource_manager.ResourceManager.set_mode / can_process (fail-closed TypeError/ValueError/PermissionError on invalid mode/task; PLAY blocked while taps disabled; advisory chain to occupancy_mask on pure in-memory synthetic GameState confirming game_taps_enabled false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for accessibility_auditor.audit_accessibility (fail-closed TypeError on non-GameState and non-dict observations; advisory chain to occupancy_mask on pure in-memory synthetic 35×35 GameState confirming eligible_groups, all safety flags false, source_state_unchanged True, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for board_transition_auditor.audit_transition (fail-closed TypeError/ValueError on non-list boards, empty/ragged, non-string/empty/whitespace cells; advisory chain to occupancy_mask on pure in-memory synthetic 35×35 boards confirming valid removal transition, no gameplay flags claimed, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for edge_confidence.analyze_board (fail-closed TypeError/ValueError on non-list board, empty/ragged rows, non-string/empty cells; advisory chain to occupancy_mask on pure in-memory synthetic 35×35 board confirming game_taps_enabled/tile_removals_verified/board_transition_verified false, all_cells_preserved true, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for geometry_adapter.apply_geometry (fail-closed TypeError/ValueError on invalid shooter/screen_center/segment/image_size/position_verified; advisory chain to occupancy_mask on pure in-memory synthetic Shooter confirming no gameplay flags claimed, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for decision_planner.plan_next_decision (fail-closed TypeError on non-GameState and non-dict reports; advisory chain to occupancy_mask on pure in-memory synthetic 35×35 GameState confirming gameplay_verified/game_taps_enabled/actions_performed false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.

- Extended synthetic offline end-to-end pipeline regressions for observation_pipeline.evaluate_observations (fail-closed TypeError on non-dict previous/current; advisory chain to occupancy_mask on pure in-memory synthetic 35×35 observation boards confirming game_taps_enabled/transition_verified/tile_removals_verified false, inputs not mutated, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for readiness_coordinator.assess (fail-closed TypeError on non-GameState and non-dict audit/calibration/identity/firing; advisory chain to occupancy_mask on pure in-memory synthetic 35×35 GameState confirming diagnostic_ready, all live flags false, original board unchanged, occupancy verified=False). No private fixtures. Offline/advisory only.
- Prior: Extended synthetic offline end-to-end pipeline regressions for solver.simulate_shot (fail-closed TypeError on non-GameState and invalid shooter_id including bool/empty; advisory chain to occupancy_mask on pure in-memory synthetic data; safety flags remain false). No private fixtures. Offline/advisory only.

## Safety invariants verified offline

- `game_taps_enabled` remains false across synthetic and unit paths
- Modules that emit advisory reports do not claim `gameplay_verified = True` on synthetic data
- Fail-closed TypeError/ValueError behaviour is exercised for malformed inputs in key modules before any filesystem or network access
