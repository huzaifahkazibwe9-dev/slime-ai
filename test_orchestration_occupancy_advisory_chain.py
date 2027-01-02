#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining orchestration.evidence_status
to occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures or real screenshots.
"""

import copy
import unittest

from orchestration import evidence_status
from occupancy_mask import build_occupancy_mask
import main


class OrchestrationOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = [
            ["red", "red", None],
            [None, "cyan", "cyan"],
            [None, None, "blue"],
        ]
        self.original_board = copy.deepcopy(self.board)
        # Incomplete synthetic reports that must keep the evidence gate closed.
        self.planning = {
            "decision": "NO_VERIFIED_PLANNING_CANDIDATES",
            "gameplay_verified": False,
            "actions_performed": False,
            "game_taps_enabled": False,
        }
        self.identity = None
        self.snapshot = None
        self.candidates = None

    def test_synthetic_orchestration_occupancy_advisory_chain(self):
        """Chain evidence_status to build_occupancy_mask on pure in-memory synthetic data.

        Confirms evidence_gate_passed remains False on incomplete reports,
        occupancy is provisional (verified=False), inputs not mutated,
        GAME_TAPS_ENABLED remains False, and fail-closed TypeError on malformed inputs.
        """
        # 1. Evidence status on incomplete reports (must fail closed)
        status = evidence_status(
            self.planning, self.identity, self.snapshot, self.candidates
        )
        self.assertIsInstance(status, dict)
        self.assertFalse(status.get("evidence_gate_passed", True))
        self.assertFalse(status.get("game_taps_enabled", True))
        self.assertFalse(status.get("actions_performed", True))
        self.assertNotIn("gameplay_verified", status)
        # Checks dict present
        self.assertIn("checks", status)
        self.assertIsInstance(status["checks"], dict)

        # 2. Occupancy mask on synthetic board (provisional, structural)
        occupancy = build_occupancy_mask(self.board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertEqual(occupancy["width"], 3)
        self.assertEqual(occupancy["height"], 3)
        self.assertGreater(occupancy["foreground_total"], 0)

        # Inputs not mutated
        self.assertEqual(self.board, self.original_board)
        self.assertEqual(self.planning["decision"], "NO_VERIFIED_PLANNING_CANDIDATES")

        # Fail-closed checks
        with self.assertRaises(TypeError):
            evidence_status("not-a-dict", None, None, None)
        with self.assertRaises(TypeError):
            evidence_status(None, "bad", None, None)
        with self.assertRaises(TypeError):
            evidence_status(None, None, None, None, shooter_capture_verified="not-bool")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])

        # Safety invariants
        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(getattr(status, "game_taps_enabled", False))
        # Occupancy never claims verification
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))


if __name__ == "__main__":
    unittest.main()
