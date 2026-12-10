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

- Extended synthetic offline end-to-end pipeline regressions (test_offline_synthetic_pipeline.py) to also chain region_graph.build_region_graph on a mixed occupied/None pure in-memory board; confirms gameplay_verified / game_taps_enabled remain false, structural checks pass, inputs not mutated, and fail-closed TypeError/ValueError on invalid inputs (non-list, empty, non-string, empty-string, non-rectangular). No private fixtures.
Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-10):
- Extended synthetic offline end-to-end pipeline with observation_region_audit.audit_observation chained to occupancy_mask on a pure in-memory synthetic screenshot observation; confirms all verification and gameplay flags remain false, inputs not mutated, occupancy provisional, and fail-closed TypeError/ValueError on invalid data. No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (test_offline_synthetic_pipeline.py) to also chain color_topology.analyze_board on a fully-filled pure in-memory board; confirms gameplay_verified / game_taps_enabled / pixel_removal_verified remain false, all cells accounted for, inputs not mutated, and fail-closed TypeError/ValueError on invalid inputs (None cells, empty labels, non-strings). No private fixtures.

****1464 tests ran, 0 failures, 17 skipped****

- Extended synthetic offline end-to-end pipeline regressions (`test_synthetic_offline_pipeline.py`) to also chain `evidence_coordinator.audit_transition` with `occupancy_mask.build_occupancy_mask` on pure in-memory boards; confirms interior-change status, `transition_verified` / `game_taps_enabled` remain false, inputs not mutated, and occupancy stays provisional. No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) to also chain `colour_mapping_auditor.audit` on pure in-memory board/shooter/mapping data (valid advisory report with `gameplay_verified` and `gameplay_taps_enabled` false, inputs not mutated, fail-closed TypeError/ValueError on invalid inputs) on top of the prior chain that included `board_transition_auditor.audit_transition`. No private fixtures.
- Extended synthetic offline end-to-end pipeline regressions (`test_offline_synthetic_pipeline.py`) to also chain `occupancy_mask.build_occupancy_mask` on a mixed occupied/background/None pure in-memory board; confirms `verified` remains false, foreground counts and mask correct, inputs not mutated, and fail-closed TypeError/ValueError on invalid inputs. No private fixtures.
- Aligned synthetic CLI fixture in `test_reachability_auditor` so `board_snapshot_id` matches `snapshot_id` (existing identity check remains strict).
- Added synthetic fail-closed regressions for `decision_planner.plan_next_decision` (safety flags always false on valid and powerup paths, state and input reports not mutated, rejects non-dict reports and non-GameState inputs, accepts empty-dict reports, invalid powerup inventory remains advisory; in-memory only; no private fixtures).
- Added synthetic fail-closed regressions for conveyor_consistency_auditor.build_consistency_report (valid advisory report with safety flags false, rejects non-dict timeline/original, invalid keys/items, non-list snapshots, invalid ammo including bool/float/negative, accepts zero ammo, inputs not mutated, error paths keep flags false; in-memory only; no private fixtures).

- Added synthetic fail-closed regressions for conveyor_timeline.build_timeline_report (valid advisory report with safety flags false, rejects non-dict observations / non-string keys / non-dict items / missing positions / invalid ammo including bool and float / negative, accepts zero ammo, inputs not mutated; in-memory only; no private fixtures).

- Added synthetic fail-closed and safety regressions for `color_matcher.build_color_match_report` (valid structure and safety flags, invalid board/shooter/threshold/rgb/ammo/id inputs, zero-ammo and empty-shooters paths; in-memory only; no private fixtures).
- Added synthetic fail-closed and safety regressions for `observation_pipeline.evaluate_observations` (missing/empty boards, invalid cell types, mismatched dimensions, safety flags always false, inputs not mutated; in-memory only; no private fixtures).
- Added extra synthetic fail-closed regressions for `screenshot_diff.board_geometry` (rejects NaN/inf/negative sizes) and `colour_difference` (accepts list/tuple, rejects bool/None); confirmed `compare` never sets verification flags. In-memory/tempfile only; no private fixtures.
- Added synthetic fail-closed regressions for `conveyor_geometry.calculate_firing_geometry` (rejects NaN/inf/bool in numeric pairs, empty/None segment; safety flags remain false; in-memory only; no private fixtures).
- Prior work on this branch includes extensive synthetic fail-closed and safety regressions across planners, auditors, vision, colour mapping, occupancy, board transitions, ammo reconciliation, annotation validation, geometry, reachability, GameState, evidence_coordinator, resource_manager, and many other modules (in-memory only; no private fixtures).
- Storage rule audit remains fail-closed and reports `UNVERIFIED_KEEP_DISABLED`.
- 17 tests remain skipped because private Level 39 / conveyor evidence fixtures are not in the public repository.

## Scope and limits

Offline/advisory only. No live gameplay taps, gameplay automation, or purchases are enabled. No device results or human labels have been fabricated. Android/Termux validation and human-reviewed labels remain blocked pending real evidence.
