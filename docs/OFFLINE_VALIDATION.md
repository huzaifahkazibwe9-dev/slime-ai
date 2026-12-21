# OFFLINE_VALIDATION.md

This document records the current offline, independently verifiable status of the slime-ai puzzle-solving system on the reliability-offline-hardening-2026-11 branch.

## Verified baseline (2026-12-21)

| Metric | Value |
|--------|-------|
| Tests collected | 2002 |
| Passed | 1985 |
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
Latest: additional edge-case regressions for conveyor_identity_matcher.validate_visual_observations / validate_visual_provenance / validate_observation_provenance (fail-closed TypeError on wrong container types; content errors for invalid position/colour/ammo/duplicates/missing/provenance collected without crash; pure, inputs not mutated; GAME_TAPS_ENABLED remains False). Also corrected a syntax error in the previous conveyor_consistency_auditor edge-case file so the suite collects cleanly.
Previous: additional edge-case regressions for conveyor_consistency_auditor.build_consistency_report (fail-closed TypeError on non-dict timeline/original, non-string/empty keys, non-dict observations, non-list snapshots; bool/negative ammo invalid without crash; valid synthetic advisory only with gameplay_taps_enabled=False / identity_verified=False; inputs not mutated).
Earlier: restored `confidence_verification_enabled: False` in reachability_confidence.annotate_report so existing advisory-chain assertions succeed; prior edge-case regressions for annotate_report / confidence_status / observation_confidence remain (fail-closed on empty/ragged/non-list matrix rows, dimension mismatch; bool lane coordinates treated as unknown; confidence matrix not mutated; planning eligibility never upgraded by confidence alone; GAME_TAPS_ENABLED remains False).

## How to re-verify

```bash
python -m unittest discover
```

All tests are offline and use only synthetic or public fixtures.
