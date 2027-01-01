## Latest offline improvement
**Added non-breaking GameState.remaining_pixels_report wrapper and unit tests:**
- New advisory report method returns ok/result/error + explicit safety flags (all False).
- Underlying remaining_pixels property contract is preserved.
- Six synthetic offline tests covering normal boards, empty boards, all-None boards, single pixel, flags, and contract preservation.
- No change to existing GameState behaviour or safety posture. Offline/advisory only; never enables taps or claims verification.

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-01-01 (added remaining_pixels_report; prior expanded source_counts_report tests)

## Current offline verification baseline

- Full unit suite: **Ran 3280 tests, 0 failures, 17 skipped** (python -m unittest discover) after this addition (prior baseline 3274; this change adds 6 tests).
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Prior recent offline improvements (retained)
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
