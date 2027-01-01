## Latest offline improvement
**Added non-breaking reachability_confidence.annotate_report_report wrapper and unit tests:**
- New advisory report function returns ok/result/error + explicit safety flags (all False).
- Underlying annotate_report contract is preserved (mutates and returns the report dict on success).
- Nine synthetic offline tests covering successful annotation, contract preservation, TypeError/ValueError fail-closed cases (non-dict report, non-list matrix, empty matrix, dimension mismatch, non-rectangular), safety flags, and no mutation of inputs.
- No change to existing reachability_confidence behaviour or safety posture. Offline/advisory only; never enables taps or claims verification.

Branch: reliability-offline-hardening-2026-11  
Last updated: 2027-01-01 (added annotate_report_report; prior sequential_firing_simulator validate_*_report)

## Current offline verification baseline

- Full unit suite: **Ran 3337 tests, 0 failures, 17 skipped** (python -m unittest discover) after this addition (prior baseline 3328; this change adds 9 tests).
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Prior recent offline improvements (retained)
- Non-breaking sequential_firing_simulator.validate_board_report and validate_shooter_report wrappers.
- Multi-step removal sequence regressions for dynamic_board_simulator.
- Non-breaking powerup_planner.score_powerup_candidates_report wrapper.
- Non-breaking firing_simulator.validate_board_report wrapper.
- Non-breaking vision.median_rgb_report wrapper.
- Non-breaking GameState.remaining_pixels_report wrapper.
- Expanded Learner.source_counts_report unit tests.
- Non-breaking Learner.source_counts_report wrapper.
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
