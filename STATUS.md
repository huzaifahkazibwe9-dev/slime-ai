## Latest offline improvement
**Added non-breaking region_detector.find_connected_regions_report wrapper:**
- New function wraps find_connected_regions (existing list-of-region-dicts contract unchanged) and returns a dict with ok, result (or None), error (or None), game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False.
- TypeError and ValueError from the underlying function surface as ok=False.
- Unit tests (9) cover synthetic success (small board), custom background, fail-closed TypeError/ValueError on non-list/empty/ragged boards, non-string background, bad cells, no mutation of input, and consistent presence of safety flags on both success and error paths.
- No change to existing region detection, connectivity logic, or any live-execution flags. Purely advisory/offline; never enables taps or claims gameplay verification.

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-31 (added find_connected_regions_report on top of create_preview_report)

## Current offline verification baseline

- Full unit suite: **Ran 3211 tests, 0 failures, 17 skipped** (python -m unittest discover) after adding find_connected_regions_report (prior create_preview_report brought the baseline to 3202).
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Prior recent offline improvements (retained)
- Non-breaking calibrate_shooter_panel.create_preview_report wrapper.
- Non-breaking controller.controller_status_report wrapper.
- Non-breaking orchestration.run_orchestration_report wrapper.
- Non-breaking snapshot_sync.synchronise_audit_report and synchronise_bundle_report wrappers.
- Additional synthetic edge-case regressions for ammo reconciliation report wrappers.
- Non-breaking evidence_coordinator.coordinate_report, storage_rule_audit.audit_storage_rules_report, vision_validator.audit_data_report, and earlier capture/pipeline/loader report wrappers.
