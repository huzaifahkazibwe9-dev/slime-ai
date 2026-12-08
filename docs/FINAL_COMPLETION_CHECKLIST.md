# FINAL COMPLETION CHECKLIST

Last updated: 2026-12-08 (reliability-offline-hardening-2026-11; directory-rejection and extended safety invariants)

This checklist tracks independently verifiable offline progress.  
Items marked **Blocked** require human evidence or private data that is not present in the public repository.

## Offline-verifiable items

| Item | Status | Evidence |
|------|--------|----------|
| Unit test suite passes with 0 failures | Complete | 1342 tests ran, 0 failures, 17 skipped (python -m unittest discover) |
| Safety flags (taps disabled, no gameplay verification claims) | Complete | Extensive synthetic regressions across advisory, simulation, and report modules |
| Fail-closed path/type validation on major entry points | Complete (ongoing) | TypeError/ValueError before filesystem access in loaders, auditors, planners, and screenshot_ingestor |
| Synthetic end-to-end advisory chain | Partial | Board → region_graph → color_topology → reachability regressions exist; more coverage possible |
| Screenshot ingestion robustness | Partial | Truncated PNG and out-of-bounds calibration now covered; further malformed-image cases possible |
| Documentation of remaining gaps | Partial | STATUS.md and OFFLINE_VALIDATION.md kept current |

## Blocked items (require external evidence)

| Item | Status | What is required |
|------|--------|------------------|
| Android / Termux device validation | Blocked | Real target-device screenshots, timings, and failure modes under Termux |
| Human-reviewed shooter labels | Blocked | Ground-truth identities, colours, and ammunition values from human reviewers |
| Private Level 39 / conveyor fixtures | Blocked | Original capture-session evidence (17 tests currently skipped) |
| Independently verified solver fixtures | Blocked | Known-correct shot sequences from human or independent solver |
| Live conveyor timing / tile-removal semantics | Blocked | Real-game observation under controlled conditions |

## Rules

- Never invent device results or human-reviewed labels.
- Never enable gameplay taps or live automation.
- Never claim 100% completion without evidence.
- Work only on feature branches; open draft PRs only.

See STATUS.md for the detailed milestone tracker.
