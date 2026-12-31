## Latest offline improvement
**Added non-breaking screenshot_diff.compare_report wrapper:**
- New function wraps compare (dict contract unchanged) and returns a dict with ok, result (or None), error (or None), game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False.
- TypeError, ValueError, FileNotFoundError and other exceptions from compare surface as ok=False. Success paths return ok=True with the underlying result dict (which already embeds safety flags).
- Unit tests (6) cover synthetic success with temporary images of reference size, fail-closed TypeError on non-path inputs, FileNotFoundError, size mismatch ValueError, safety flag presence on both success and error paths, and underlying contract preservation.
- No change to existing comparison logic or any live-execution flags. Purely advisory/offline; never enables taps or claims gameplay verification.

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-31 (added screenshot_diff.compare_report on top of command_dispatcher report wrappers)

## Current offline verification baseline

- Full unit suite: **Ran 3230 tests, 0 failures, 17 skipped** (python -m unittest discover) after adding the wrapper (prior command_dispatcher wrappers brought the baseline to 3224; this change adds 6 tests).
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Prior recent offline improvements (retained)
- Non-breaking command_dispatcher.system_status_report and send_command_report wrappers.
- Non-breaking shooter_detector.assess_color_sample_report wrapper.
- Non-breaking region_detector.find_connected_regions_report wrapper.
- Non-breaking calibrate_shooter_panel.create_preview_report wrapper.
- Non-breaking controller.controller_status_report wrapper.
- Non-breaking orchestration.run_orchestration_report wrapper.
- Non-breaking snapshot_sync.synchronise_audit_report and synchronise_bundle_report wrappers.
- Additional synthetic edge-case regressions for ammo reconciliation report wrappers.
- Non-breaking evidence_coordinator.coordinate_report, storage_rule_audit.audit_storage_rules_report, vision_validator.audit_data_report, and earlier capture/pipeline/loader report wrappers.
