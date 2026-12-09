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

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-09):
- Added synthetic fail-closed and safety regressions for color_matcher.build_color_match_report (rejects non-dict inputs, invalid thresholds, empty/non-rectangular/invalid raw_rgb, malformed shooters/ammo; advisory report keeps confirmed_targets, gameplay_colour_mapping_verified, and game_taps_enabled false; does not mutate inputs; in-memory only; no private fixtures)
- Extended CI matrix to Python 3.10, 3.11, 3.12 and 3.14 so the full offline unit suite is validated on all supported versions
- Made storage_rule_audit.audit_storage_rules resilient to OSError on diagnostic report write (sandbox/filesystem issues no longer abort the audit; safety checks still enforced; report documents the write failure)
- Added synthetic status-path regressions for evidence_coordinator.audit_transition (interior, edge-only, suspicious uniform edge, and undersized board rejection; in-memory only; no private fixtures)
- Added synthetic fail-closed regression for evidence_coordinator.coordinate rejecting directory paths (IsADirectoryError/OSError/FileNotFoundError; tempfile only; no private fixtures)
- Added synthetic fail-closed edge-case regressions for capture_provenance.parse_aware_capture_timestamp and validate_capture_session_id (non-string, empty, invalid formats; in-memory only; no private fixtures)
- Added synthetic regression confirming occupancy_mask.build_occupancy_mask and region_graph.build_region_graph keep verified/gameplay flags false on synthetic boards (in-memory only; no private fixtures)
- Added synthetic regression confirming color_topology.analyze_board keeps gameplay_verified, pixel_removal_verified, and game_taps_enabled false on a synthetic rectangular board of non-empty string labels (in-memory only; no private fixtures)
- Added synthetic safety regression for board_transition_auditor.audit_transition confirming reports stay advisory (no gameplay/tap claims; in-memory only; no private fixtures)
- Added additional synthetic fail-closed and safety regressions for ammo_reconciliation (validate_ammo_observation and reconcile_simulated_ammo; in-memory only; no private fixtures)
- Added synthetic fail-closed regressions for geometry_validation.validate_calibration (non-dict inputs, missing or invalid verified_by_user, invalid image_size/board_grid; in-memory only; no private fixtures)
- Added comprehensive AST-based safety regression scanning all non-test Python modules to confirm no production source assigns True to safety-critical tap or verification flags (source read only; no private fixtures or execution)
- Added synthetic fail-closed regression for screenshot_ingestor.extract_board rejecting directory paths (FileNotFoundError/IsADirectoryError; tempfile only; no private fixtures)
- Added synthetic AST-based safety regression for diagnostic scripts confirming no True assignments to tap flags (no execution or private fixtures)
- Extended synthetic safety-invariants regression to confirm command_dispatcher.TAP_ENABLED and controller.tap_enabled remain False
****1389 tests ran, 0 failures, 17 skipped****
- Restored full content of test_resource_manager.py (previously overwritten with a placeholder that caused a load error); covers mode transitions, fail-closed TypeError on non-string inputs, and taps remaining disabled (in-memory only; no private fixtures)

Recent offline-verifiable changes on this branch:
- Restored full content of test_synthetic_offline_pipeline.py (previously reduced to a placeholder that caused a load error)
- Added synthetic fail-closed regressions for evidence_coordinator.audit_transition (non-list, mismatched dimensions, non-rectangular boards; in-memory only; no private fixtures)
- Added synthetic fail-closed and positive-path regressions for conveyor_timeline.build_timeline_report (invalid inputs raise TypeError/ValueError; advisory report keeps taps disabled; in-memory only; no private fixtures)
- Added synthetic fail-closed regressions for screenshot_diff.compare (directory paths and truncated PNG; tempfile only; no private fixtures)
- Added synthetic fail-closed regressions for screenshot_ingestor.extract_board (truncated PNG header raises UnidentifiedImageError; out-of-bounds calibration raises ValueError; tempfile only; no private fixtures)

- Extended synthetic safety-flags regression to additional advisory modules confirming taps remain disabled (in-memory only; no private fixtures)
- Extended synthetic safety-flags regression to pure advisory planners and auditors confirming taps remain disabled (in-memory only)
- Extended synthetic safety-flags regression to core engine and solver modules confirming taps remain disabled (in-memory only)
- Added synthetic solver-shot regression confirming matching shot on provisional board structure decreases ammunition while keeping taps disabled (in-memory only)
