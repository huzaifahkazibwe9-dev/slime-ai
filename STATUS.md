## Latest offline improvement
**Added non-breaking Learner.source_counts_report wrapper:**
- New method wraps Learner.source_counts and returns a dict with ok, result (or None), error (or None), game_taps_enabled: False, live_execution_allowed: False, and gameplay_verified: False.
- Currently the underlying method does not raise; success paths return ok=True with the list of (source, count) tuples.
- Defensive Exception handling present but unused. No change to existing logic, database schema, or any live-execution flags. Purely advisory/offline; never enables taps or claims gameplay verification.
- Unit tests (4) cover counts, empty DB, flags, and underlying contract preservation.

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-01-01 (added Learner.source_counts_report on top of history_report)

## Current offline verification baseline

- Full unit suite: **Ran 3272 tests, 0 failures, 17 skipped** (python -m unittest discover) after adding the wrapper (prior history_report baseline was 3268; this change adds 4 tests).
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Prior recent offline improvements (retained)
- Non-breaking Learner.history_report wrapper.
- Non-breaking Learner.confidence_report wrapper.
- Non-breaking Learner.record_report wrapper.
- Non-breaking sequential_firing_simulator.simulate_shooter_report wrapper.
- Non-breaking color_matcher.build_color_match_candidates_report wrapper.
- Non-breaking screenshot_diff.compare_report wrapper.
- Non-breaking command_dispatcher report wrappers.
- Non-breaking shooter_detector.assess_color_sample_report wrapper.
- Non-breaking region_detector.find_connected_regions_report wrapper.
- Non-breaking calibrate_shooter_panel.create_preview_report wrapper.
- Non-breaking controller.controller_status_report wrapper.
- Non-breaking orchestration.run_orchestration_report wrapper.

