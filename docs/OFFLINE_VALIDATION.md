# OFFLINE_VALIDATION.md

This document records the current offline, independently verifiable status of the slime-ai puzzle-solving system on the reliability-offline-hardening-2026-11 branch.

## Verified baseline (2026-12-20)

| Metric | Value |
|--------|-------|
| Tests collected | 1820 |
| Passed | 1803 |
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
Latest: synthetic stable-core-auditor readiness-occupancy advisory chain (stable_core_auditor.audit_pair -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic numpy arrays only; no private screenshots or device interaction.

Previous: synthetic reachability-confidence-readiness-occupancy advisory chain (reachability_confidence.annotate_report -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

Previous: synthetic command-dispatcher-readiness-occupancy advisory chain (command_dispatcher.send_command -> readiness.assess -> occupancy_mask.build_occupancy_mask). Pure synthetic data only; no private fixtures or device interaction.

Multiple modules have been chained to `readiness_coordinator.assess` and `occupancy_mask.build_occupancy_mask` (and similar) using only pure in-memory synthetic data. Each chain confirms:

- The source analysis remains advisory / provisional.
- Readiness stays diagnostic-only (`diagnostic_ready` may be true on valid 35×35 states; `game_taps_enabled` and `autonomous_play_ready` remain false).
- Occupancy mask remains unverified.
- Fail-closed behaviour on bad inputs.

## How to re-verify

```bash
python -m unittest discover
```

All tests are offline and use only synthetic or public fixtures.
