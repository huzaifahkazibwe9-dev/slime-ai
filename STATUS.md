# STATUS.md

Branch: reliability-offline-hardening-2026-11  
Last updated: 2026-12-23

## Current offline verification baseline

- Full unit suite: **Ran 2326 tests, 0 failures, 17 skipped** (python -m unittest discover; OK)
- The 17 skipped tests require private Level 39 / conveyor fixtures not present in the public repository.

- GAME_TAPS_ENABLED remains False across all modules.
- No synthetic or advisory path claims gameplay_verified, live execution, or human-reviewed accuracy.

## Latest offline improvement
**capture_pipeline additional edge-case regressions:** Added test_additional_edge_case_capture_pipeline.py covering fail-closed ValueError on non-dict JSON, non-list/wrong-length/bool panel_bounds, empty/whitespace session_id, and invalid timestamp formats. Pure synthetic valid path leaves source config file unmutated and sets no gameplay/live/tap flags. run_capture_pipeline rejects malformed config before any subprocess. GAME_TAPS_ENABLED remains False. Full suite: 2326 tests, 0 failures, 17 skipped.

Previous:
**execution_engine explicit advisory flags and additional edge-case regressions:** `run_dry_simulation` and `_run_multi_batch_schedule_unchecked` now always set `gameplay_verified=False` and `game_taps_enabled=False` (in addition to existing `live_execution_allowed=False` / `gameplay_actions_performed=False`). Added `test_additional_edge_case_execution_engine.py` covering fail-closed TypeError/ValueError on non-GameState and bad max_candidates (bool/0/negative/float/str/None), invalid GameState validation path, pure synthetic valid dry-run and empty multi-batch paths confirming unmutated source state and explicit advisory flags. GAME_TAPS_ENABLED remains False. Full suite: 2318 tests, 0 failures, 17 skipped.

Previous:
**controller additional edge-case regressions:** Added test_additional_edge_case_controller.py covering status() fail-closed on malformed/non-dict JSON reports (returns empty/safe status with no plan promotion), plan() exception path returns error without live actions, RESUME after PAUSE restores planning, and status/execute never enable taps even with malicious external report claiming readiness. All paths keep touch_events_sent=False / live_execution_allowed=False. GAME_TAPS_ENABLED remains False. Full suite: 2312 tests, 0 failures, 17 skipped.

Previous:
**evidence_coordinator.audit_transition additional edge-case regressions:** Added test_additional_edge_case_evidence_coordinator.py covering fail-closed TypeError/ValueError on non-list boards, mismatched/empty dimensions, non-list rows, invalid cells (non-str/None), non-rectangular boards, and invalid is_edge width/dimensions. Pure synthetic valid paths (unchanged, interior change, edge change, suspicious uniform edge) leave source boards unmutated and set explicit advisory flags (transition_verified=False, tile_removals_verified=False, game_taps_enabled=False). GAME_TAPS_ENABLED remains False. Full suite: 2307 tests, 0 failures, 17 skipped.

Previous:
**firing_evaluator explicit advisory flags and additional edge-case regressions:** trace_firing_path and evaluate_firing_target now always set gameplay_verified=False, game_taps_enabled=False, live_execution_allowed=False and gameplay_actions_performed=False on their results. Added test_additional_edge_case_firing_evaluator.py covering fail-closed TypeError/ValueError on non-GameState, bad direction (non-str/empty/whitespace/unknown/bool), bad entry_cell (wrong length/non-int/bool/None), bad shooter_colour (empty/whitespace/bool/non-str), plus pure synthetic valid/empty/match/blocked/no-target paths confirming unmutated source state and explicit advisory flags. GAME_TAPS_ENABLED remains False. Full suite: 2299 tests, 0 failures, 17 skipped.

Previous:
**screenshot_observation_loader additional edge-case regressions:** Added test_additional_edge_case_screenshot_observation_loader.py covering fail-closed TypeError/ValueError on non-int/non-positive level, non-str/Path paths, non-dict observation/shooter data, invalid grid_size/image_size/bounds, board row mismatch, and confirmed valid synthetic path remains advisory (gameplay_verified/game_taps_enabled/vision_classification_verified all False, no mutation). Full suite: 2292 tests, 0 failures, 17 skipped.

Previous:
**command_dispatcher fail-closed hardening:** send_command now catches OSError/TimeoutExpired around subprocess so missing Android tools (e.g. offline CI) return False without crashing. Added test_additional_edge_case_command_dispatcher.py covering TypeError, empty/whitespace, TAP blocked, unknown commands, missing-tool and timeout paths. TAP_ENABLED remains False. Full suite: 2283 tests, 0 failures, 17 skipped.

Previous:
**firing_adapter explicit advisory flags:** `evaluate_lane_target` now always sets `game_taps_enabled=False`, `gameplay_verified=False` and `live_execution_allowed=False` on its result. Added `test_additional_edge_case_firing_adapter.py` covering fail-closed TypeError/ValueError on non-GameState, bad direction (non-str/empty/whitespace/unknown), bad lane (non-int/bool/out-of-range), bad shooter_colour, plus pure synthetic valid/empty paths confirming unmutated state and advisory-only flags. Updated two existing advisory-chain tests to assert the explicit False values. Full suite now: 2274 tests, 0 failures, 17 skipped. Offline/advisory only. No private fixtures. GAME_TAPS_ENABLED remains False.

Previous: edge_change_guard non-list-row hardening.

Previous: Critical restore of `shooter_loader.py` from placeholder corruption; full suite recovered to 2252 then grew with additional edge-case work.

## Remaining offline work

- Additional edge-case regressions for remaining advisory modules (ongoing).
- Broader end-to-end fixture coverage (blocked on private Level 39 evidence).

## Blocked (requires external evidence)

- Android / Termux device validation with real screenshots and timings.
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels.
- Live-game conveyor timing and tile-removal semantics verification.

Offline/advisory scope only. No gameplay taps, automation, or purchases enabled. No device results or human labels fabricated.
