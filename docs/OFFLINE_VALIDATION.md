# Offline Validation Guide

This document describes the supported offline validation path for Slime AI.
It does **not** claim device validation or gameplay verification.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt` (`Pillow`, `numpy`)
- No live game interaction is performed by any command below

## Quick offline checks

```bash
# Syntax check of deployment scripts
bash -n build_pipeline.sh deploy_termux.sh

# Compile all Python modules
python -m compileall -q .

# Run the full unit test suite
python -m unittest discover -v
```

## Current verified baseline

Latest verified local baseline (reliability-offline-hardening-2026-11, 2026-12-12):

**1458 tests ran, 0 failures, 17 skipped**

- **Critical restoration:** `test_synthetic_offline_pipeline.py` had been accidentally truncated to a 39-line placeholder by intermediate commits. Restored full content (112 test methods) from last known-good revision, recovering the complete synthetic offline advisory / fail-closed chain coverage (conveyor_geometry.calculate_firing_geometry, color_components.find_components, edge_confidence.analyze_board, accessibility_auditor, capture_provenance helpers, colour_mapping_auditor.audit, occupancy chains, planning_gate, readiness_coordinator, orchestration.evidence_status, and related modules). No private fixtures. Offline/advisory only.
- Safety flags (game_taps_enabled, gameplay_verified, actions_performed, etc.) remain false throughout the synthetic path. Inputs are not mutated. Invalid inputs raise TypeError/ValueError (fail-closed).
- 17 tests remain skipped because private Level 39 / conveyor evidence fixtures are not in the public repository.

## Scope and limits

Offline/advisory only. No live gameplay taps, gameplay automation, or purchases are enabled. No device results or human labels have been fabricated. Android/Termux validation and human-reviewed labels remain blocked pending real evidence.
