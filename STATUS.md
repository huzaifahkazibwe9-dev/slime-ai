## Latest offline improvement
**Added non-breaking calibrate_shooter_panel.create_preview_report wrapper:**
- New function wraps create_preview (existing dict contract unchanged) and returns a dict with ok, result (or None), error (or None), game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False.
- TypeError, ValueError, OSError, FileNotFoundError, and UnidentifiedImageError from the underlying function surface as ok=False.
- Unit tests (6) cover synthetic success (tiny PNG), underlying contract preservation, TypeError paths on bad source types, ValueError on invalid step/max_width, missing file, and consistent presence of safety flags on both success and error paths.
- No change to existing preview generation, coordinate labelling, or any live-execution flags. Purely advisory/offline; never enables taps or claims gameplay verification.

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-31 (added create_preview_report on top of controller_status_report)

## Current offline verification baseline

- Full unit suite: **Ran 3202 tests, 0 failures, 17 skipped** (python -m unittest discover) after adding create_preview_report (prior controller wrapper brought the baseline to ~3191).
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Prior recent offline improvements (retained)
- Non-breaking controller.controller_status_report wrapper.
- Non-breaking orchestration.run_orchestration_report wrapper.
- Non-breaking snapshot_sync.synchronise_audit_report and synchronise_bundle_report wrappers.
- Additional synthetic edge-case regressions for ammo reconciliation report wrappers.
- Non-breaking evidence_coordinator.coordinate_report, storage_rule_audit.audit_storage_rules_report, vision_validator.audit_data_report, and earlier capture/pipeline/loader report wrappers.
