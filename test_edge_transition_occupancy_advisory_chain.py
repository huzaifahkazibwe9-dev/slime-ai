#!/usr/bin/env python3
"""Synthetic offline advisory chain: edge-change inspection to board-transition audit to occupancy mask.

Chains edge_change_guard.inspect_edge_changes to board_transition_auditor.audit_transition
and occupancy_mask.build_occupancy_mask on pure in-memory synthetic boards.
Confirms advisory/structural outputs only, inputs not mutated, occupancy provisional
(verified=False), GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs.

No private fixtures. Offline/advisory only. No gameplay taps.
"""

import copy
import unittest

from board_transition_auditor import audit_transition
from edge_change_guard import inspect_edge_changes
from occupancy_mask import build_occupancy_mask
import main


class EdgeTransitionOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.before = [
            ["red", "red", None],
            ["blue", None, "blue"],
            [None, "green", "green"],
        ]
        self.after = [
            ["red", "red", None],
            ["blue", None, None],  # one removal
            [None, "green", "green"],
        ]
        self.original_before = copy.deepcopy(self.before)
        self.original_after = copy.deepcopy(self.after)

    def test_synthetic_edge_transition_occupancy_chain(self):
        """Chain inspect_edge_changes to audit_transition to occupancy_mask.
        Confirms advisory outputs, no mutation, provisional occupancy,
        GAME_TAPS_ENABLED remains False.
        """
        edge_report = inspect_edge_changes(self.before, self.after)
        self.assertIsInstance(edge_report, dict)
        self.assertEqual(edge_report["status"], "EDGE_CHANGE_REQUIRES_VALIDATION")
        self.assertFalse(edge_report.get("board_transition_verified", True))
        self.assertFalse(edge_report.get("game_taps_enabled", True))
        self.assertGreaterEqual(edge_report["changed_cells"], 1)

        transition_report = audit_transition(self.before, self.after)
        self.assertIsInstance(transition_report, dict)
        self.assertTrue(transition_report["valid"])
        self.assertEqual(transition_report["removed"], 1)
        self.assertEqual(transition_report["added"], 0)
        # Explicit fail-closed
        self.assertIn("gameplay_verified", transition_report)
        self.assertFalse(transition_report["gameplay_verified"])
        self.assertIn("board_transition_verified", transition_report)
        self.assertFalse(transition_report["board_transition_verified"])

        occupancy = build_occupancy_mask(self.after)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertFalse(occupancy.get("game_taps_enabled", False))

        # Inputs not mutated
        self.assertEqual(self.before, self.original_before)
        self.assertEqual(self.after, self.original_after)

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(None, self.after)
        with self.assertRaises((TypeError, ValueError)):
            inspect_edge_changes(self.before, "not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            audit_transition([], self.after)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[1, 2], [3]])

    def test_game_taps_remain_disabled(self):
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
