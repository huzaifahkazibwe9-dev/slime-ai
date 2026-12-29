# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-29 (added explicit live_execution_allowed: False and gameplay_verified: False to level_loader.load_level audit dict)

## Current offline verification baseline

- Full unit suite: **Ran 2710 tests, 0 failures, 17 skipped** (python -m pytest; 2693 passed, 17 skipped) after adding explicit live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False to the audit dict returned by level_loader.load_level() (legacy baseline path). Prior calibrate_shooter_panel.create_preview, vision.analyse, conveyor_identity_matcher reports, screenshot_diff.compare, snapshot_sync.validate_capture_freshness / synchronise_audit / synchronise_bundle, solver.ShotResult, resource_manager.status / power-up advisory returns, board_loader, conveyor_timeline / conveyor_simulator.report / shooter_detector.assess_color_sample flags, screenshot_ingestor / screenshot_observation_loader restoration, and all earlier fail-closed hardening remain intact.
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
**Added explicit live_execution_allowed: False, gameplay_verified: False, and game_taps_enabled: False to level_loader.load_level audit:**  
- The audit dict returned alongside the GameState on the legacy baseline path now includes the three explicit safety flags (all False).  
- No behavioural change to state construction, validation, or input mutation.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only. Additional edge-case regression added for annotation_validator (float/negative ammo rejection).

## Previous offline improvement
**Added explicit live_execution_allowed: False and gameplay_verified: False to calibrate_shooter_panel.create_preview:**  
- The metadata dict returned by create_preview() now includes game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False.  
- Print statements updated for consistency. No behavioural change to image processing, preview generation, or input mutation.  
- GAME_TAPS_ENABLED remains False. Pure offline/advisory only. Existing advisory-chain regression strengthened to assert the explicit flags.

## Safety
- GAME_TAPS_ENABLED remains False.
- No gameplay taps, live automation, or purchases enabled.
- No device results or human-reviewed labels fabricated.
