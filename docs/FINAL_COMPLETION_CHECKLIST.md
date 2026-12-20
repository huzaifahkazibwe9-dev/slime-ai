# Final Completion Checklist

This checklist tracks offline-verifiable work toward a reliable puzzle-solving system.
Items marked **Blocked** require human evidence or private data that is not present in the public repository.

## Offline unit tests
- [x] Full unit suite runs with 0 failures

- [x] Latest verified local baseline: **1869 tests collected, 1852 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding additional edge-case regressions for powerups.can_afford / purchase_plan / describe_power_up_use and validate)
- [x] Previous verified local baseline: **1862 tests collected, 1845 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding additional edge-case regressions for resource_manager.set_mode / can_process)
- [x] Previous verified local baseline: **1857 tests collected, 1840 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding additional edge-case regressions for colour_mapping_auditor.distance / _valid_rgb)
- [x] Previous verified local baseline: **1843 tests collected, 1826 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding additional edge-case regressions for firing_observation.validate_observation)
- [x] Previous verified local baseline: **1830 tests collected, 1813 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding additional negative-integer edge-case regressions for ammo_reconciliation)
- [x] Previous verified local baseline: **1824 tests collected, 1807 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding synthetic timeline-consistency-readiness-occupancy advisory chain)
- [x] Previous verified local baseline: **1822 tests collected, 1805 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding synthetic conveyor-identity-matcher-readiness-occupancy advisory chain)
- [x] Previous verified local baseline: **1820 tests collected, 1803 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding synthetic stable-core-auditor readiness-occupancy advisory chain)

- [x] Previous verified local baseline: **1817 tests collected, 1800 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding synthetic reachability-confidence-readiness-occupancy advisory chain)
- [x] Previous verified local baseline: **1811 tests collected, 1794 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding synthetic level-loader-readiness-occupancy advisory chain)
- [x] Previous verified local baseline: **1805 tests collected, 1788 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-20; after adding synthetic vision-validator-readiness-occupancy advisory chain)
- [x] Previous verified local baseline: **1803 tests collected, 1786 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-19; after adding synthetic screenshot-observation-loader-readiness-occupancy advisory chain)
- [x] Previous verified local baseline: **1801 tests collected, 1784 passed, 0 failures, 17 skipped** (python -m unittest discover, 2026-12-19; after adding synthetic sequential-firing-simulator-readiness-occupancy advisory chain)

- [x] CI matrix covers Python 3.10, 3.11, 3.12 and 3.14
- [ ] 17 evidence-gated tests remain skipped (private Level 39 / conveyor fixtures not in public repo)

## Safety invariants
- [x] Gameplay taps remain disabled across all modules
- [x] No module claims gameplay_verified = True on synthetic data
- [x] Fail-closed TypeError/ValueError on malformed inputs before filesystem access in key modules

## Remaining offline work
- [x] Synthetic offline end-to-end pipeline regressions added (in-memory chain of auditors/planners with safety flags false)
- [ ] Broader end-to-end fixture coverage (blocked on private Level 39 evidence)
- [ ] Additional edge-case regressions for remaining advisory modules
- [ ] Continuous documentation of blockers in STATUS.md

## Blocked items
- Android / Termux device validation with real screenshots and timings
- Human-reviewed shooter identity, colour, ammunition, and bonded-group labels
- Live-game conveyor timing and tile-removal semantics verification
