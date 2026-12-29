# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-29 (added explicit live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False to every region dict returned by region_detector.find_connected_regions)

## Current offline verification baseline

- Full unit suite: **Ran 2710 tests, 0 failures, 17 skipped** (python -m pytest; 2693 passed, 17 skipped) after adding explicit live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False to every region dict returned by region_detector.find_connected_regions. Prior command_dispatcher.system_status, controller.status, capture_pipeline.load_capture_config, and all earlier fail-closed hardening remain intact. Prior controller.status, capture_pipeline.load_capture_config, level_loader.load_level audit, calibrate_shooter_panel.create_preview, vision.analyse, conveyor_identity_matcher reports, screenshot_diff.compare, snapshot_sync.validate_capture_freshness / synchronise_audit / synchronise_bundle, solver.ShotResult, resource_manager.status / power-up advisory returns, board_loader, conveyor_timeline / conveyor_simulator.report / shooter_detector.assess_color_sample flags, screenshot_ingestor / screenshot_observation_loader restoration, and all earlier fail-closed hardening remain intact.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
**Added explicit live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False to region_detector.find_connected_regions:**  
- Every region dict now includes the three explicit safety flags (all False).  
- No behavioural change to region detection, board mutation, or input validation.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only. Existing unit and advisory-chain tests strengthened to assert the explicit flags.

## Previous offline improvement
**Added explicit live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False to command_dispatcher.system_status:**  
- The dict returned by system_status() now includes the three explicit safety flags (all False) plus tap_enabled.  
- No behavioural change to command dispatch, TAP_ENABLED, or input mutation.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only. Existing unit tests strengthened to assert the explicit flags.

## Earlier offline improvement
**Added explicit live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False to controller.status:**  
- The dict returned by controller.status() now includes the three explicit safety flags (all False).  
- No behavioural change to readiness evaluation, plan availability, or input mutation.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only. Existing unit tests strengthened to assert the explicit flags.

## Earlier offline improvement
**Added explicit live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False to capture_pipeline.load_capture_config:**  
- The audit dict returned alongside the GameState on the legacy baseline path now includes the three explicit safety flags (all False).  
- No behavioural change to state construction, validation, or input mutation.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only. Additional edge-case regression added for annotation_validator (float/negative ammo rejection).

## Safety
- GAME_TAPS_ENABLED remains False.
- No gameplay taps, live automation, or purchases enabled.
- No device results or human-reviewed labels fabricated.