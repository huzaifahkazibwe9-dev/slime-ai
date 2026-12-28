# Offline Validation

Branch: reliability-offline-hardening-2026-11

## Current baseline (2026-12-28, after adding live_execution_allowed: False and gameplay_verified: False to solver.ShotResult)

- Full unit suite: 2707 tests, 0 failures, 17 skipped.
- Latest additions: solver.ShotResult now defaults live_execution_allowed: False and gameplay_verified: False on all simulate_shot return paths. test_solver.py and internal test_simulator assert the flags. Prior: resource_manager.status() and powerups.purchase_plan / describe_power_up_use, board_loader.load_board, conveyor_timeline, ConveyorSimulator.report, shooter_detector.assess_color_sample, restored complete screenshot_ingestor and screenshot_observation_loader, palette_calibration, observation_region_audit, reachability_confidence, firing_simulator, planning_gate, color_components, and many earlier modules. Pure in-memory / offline artefact staging only. GAME_TAPS_ENABLED remains False.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.
- All advisory and diagnostic paths keep GAME_TAPS_ENABLED = False, gameplay_verified = False, and live_execution_allowed = False.
- Synthetic edge-case regressions cover fail-closed TypeError/ValueError behaviour across dozens of modules.

## Scope

Offline structural integrity, fail-closed input validation, and advisory simulation only.  
Does not establish live-game colour accuracy, conveyor mechanics, shooter identity, or Android/Termux readiness.

## Blockers

- Private evidence fixtures for Level 39 and conveyor observations.
- Human-reviewed labels for shooter identity, colour, ammunition, and bonded groups.
- Device-side screenshots, timings, and failure modes.
