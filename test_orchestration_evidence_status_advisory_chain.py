#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for orchestration.evidence_status.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from orchestration import evidence_status
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_evidence():
    """Minimal valid-looking evidence dicts for offline advisory testing."""
    base = {
        "board_snapshot_id": "sha256:" + "a" * 64,
        "capture_session_id": "synthetic-session-1",
        "captured_at": "2026-12-16T10:00:00+00:00",
        "timestamp_identified": True,
    }
    planning = {**base, "conveyor_timing_calibrated": False, "capture_freshness_verified": False}
    identity = {**base, "snapshot_linked": True, "capture_session_linked": True}
    snapshot = {**base, "synchronised": False, "planning_allowed_by_sync": False}
    candidates = {**base, "identity_verified": False, "candidate_provenance_verified": False}
    return planning, identity, snapshot, candidates


class OrchestrationEvidenceStatusAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.planning, self.identity, self.snapshot, self.candidates = _make_synthetic_evidence()
        self.original_planning = copy.deepcopy(self.planning)
        self.original_identity = copy.deepcopy(self.identity)
        self.original_snapshot = copy.deepcopy(self.snapshot)
        self.original_candidates = copy.deepcopy(self.candidates)
        self.occupancy_board = [["cyan", None], [None, "white"]]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_evidence_status_advisory_chain(self):
        """Extend synthetic offline pipeline with evidence_status chained to
        occupancy_mask on pure in-memory synthetic evidence dicts.
        Confirms advisory result (game_taps_enabled/actions_performed remain False,
        evidence_gate_passed only when all checks true which they are not here),
        inputs not mutated, occupancy provisional (verified=False),
        and fail-closed TypeError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        result = evidence_status(self.planning, self.identity, self.snapshot, self.candidates)
        self.assertIsInstance(result, dict)
        self.assertIn("checks", result)
        self.assertIn("evidence_gate_passed", result)
        self.assertFalse(result.get("evidence_gate_passed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("actions_performed", True))

        # Source inputs not mutated
        self.assertEqual(self.planning, self.original_planning)
        self.assertEqual(self.identity, self.original_identity)
        self.assertEqual(self.snapshot, self.original_snapshot)
        self.assertEqual(self.candidates, self.original_candidates)

        # Chain to occupancy_mask on a synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(self.occupancy_board))
        self.assertFalse(occupancy.get("verified", True))
        # Occupancy is provisional; no verification claimed

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety flags remain false
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_invalid_inputs(self):
        """Confirm fail-closed TypeError before any evaluation."""
        valid_p, valid_i, valid_s, valid_c = _make_synthetic_evidence()

        with self.assertRaises(TypeError):
            evidence_status("not-a-dict", valid_i, valid_s, valid_c)


        # According to code: if value is not None and not dict, raise. So None is ok.
        # Test non-dict non-None
        with self.assertRaises(TypeError):
            evidence_status(valid_p, 42, valid_s, valid_c)

        with self.assertRaises(TypeError):
            evidence_status(valid_p, valid_i, valid_s, valid_c, shooter_capture_verified="not-bool")

        with self.assertRaises(TypeError):
            evidence_status(valid_p, valid_i, "bad", valid_c)
