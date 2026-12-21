# OFFLINE_VALIDATION.md

This document records the current offline, independently verifiable status of the slime-ai puzzle-solving system on the reliability-offline-hardening-2026-11 branch.

## Verified baseline (2026-12-21)

| Metric | Value |
|--------|-------|
| Tests collected | 1980 |
| Passed | 1963 |
| Failed | 0 |
| Skipped | 17 |
| Command | `python -m unittest discover` |

Skipped tests are evidence-gated on private Level 39 / conveyor fixtures that are not in the public repository. They are not counted as passing.

## Safety invariants (verified by tests)

- `GAME_TAPS_ENABLED` remains `False` in all modules and after every advisory chain.
- No module sets `gameplay_verified = True`, `live_execution_allowed = True`, or equivalent on synthetic data.
- Key entry points fail closed with `TypeError` / `ValueError` on malformed inputs before filesystem or side-effect access.
- Source inputs (boards, GameState, observations) are not mutated by advisory functions.

## Synthetic advisory chains
Latest: additional edge-case regressions for conveyor_geometry.calculate_firing_geometry and audit_saved_calibration (fail-closed TypeError/ValueError on malformed segment/numeric pairs/dimensions; advisory only, game_taps_enabled remains False, inputs not mutated).
Previous: restored `confidence_verification_enabled: False` in reachability_confidence.annotate_report so existing advisory-chain assertions succeed; prior edge-case regressions for annotate_report / confidence_status / observation_confidence remain (fail-closed on empty/ragged/non-list matrix rows, dimension mismatch; bool lane coordinates treated as unknown; confidence matrix not mutated; planning eligibility never upgraded by confidence alone; GAME_TAPS_ENABLED remains False).
Earlier: additional edge-case regressions for powerup_planner.score_powerup_candidates and evaluate_powerup_candidates (fail-closed on non-dict/ineligible results, invalid weights, non-inventory; inputs not mutated; safety flags false; GAME_TAPS_ENABLED remains False).

## How to re-verify

```bash
python -m unittest discover
```

All tests are offline and use only synthetic or public fixtures.
