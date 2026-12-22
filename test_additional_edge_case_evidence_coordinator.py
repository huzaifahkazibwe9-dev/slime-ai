#!/usr/bin/env python3
"""Additional edge-case regressions for evidence_coordinator.audit_transition.

Fail-closed TypeError/ValueError on malformed boards. Pure synthetic valid
paths leave source boards unmutated and set explicit advisory flags
(transition_verified=False, tile_removals_verified=False, game_taps_enabled=False).
No private fixtures. Offline/advisory only. GAME_TAPS_ENABLED remains False.
"""

import copy
import unittest

from evidence_coordinator import audit_transition, is_edge


class AdditionalEdgeCaseEvidenceCoordinatorTests(unittest.TestCase):
    def test_audit_rejects_non_list_boards(self):
        for bad in (None, "board", {}, 1, True, False):
            with self.assertRaises(TypeError):
                audit_transition(bad, [["red"]])
            with self.assertRaises(TypeError):
                audit_transition([["red"]], bad)

    def test_audit_rejects_mismatched_or_empty_dimensions(self):
        with self.assertRaises(ValueError):
            audit_transition([], [["red"]])
        with self.assertRaises(ValueError):
            audit_transition([["red"]], [["red"], ["blue"]])
        with self.assertRaises(ValueError):
            audit_transition([["red"]], [])

    def test_audit_rejects_non_list_rows(self):
        with self.assertRaises(TypeError):
            audit_transition([["red"], "not-a-row"], [["red"], ["blue"]])
        with self.assertRaises(TypeError):
            audit_transition([["red"], ["blue"]], [["red"], None])

    def test_audit_rejects_invalid_cells(self):
        for bad in (1, True, False, [], {}, 0.5):
            with self.assertRaises(TypeError):
                audit_transition([[bad]], [["red"]])
            with self.assertRaises(TypeError):
                audit_transition([["red"]], [[bad]])

    def test_audit_rejects_non_rectangular(self):
        with self.assertRaises(ValueError):
            audit_transition([["red", "blue"], ["red"]], [["red", "blue"], ["red"]])
        with self.assertRaises(ValueError):
            audit_transition([["red"], ["blue", "green"]], [["red"], ["blue"]])

    def test_is_edge_rejects_invalid_width_or_dimensions(self):
        with self.assertRaises(ValueError):
            is_edge(0, 0, 5, 5, width=0)
        with self.assertRaises(ValueError):
            is_edge(0, 0, 5, 5, width=3)  # 2*3+1=7 > 5
        with self.assertRaises(ValueError):
            is_edge(0, 0, 4, 5, width=2)

    def test_pure_synthetic_valid_paths_unmutated_with_advisory_flags(self):
        # Unchanged
        board = [["red", "blue"], ["green", None]]
        original = copy.deepcopy(board)
        result = audit_transition(board, board)
        self.assertEqual(result["status"], "UNCHANGED")
        self.assertEqual(result["changed_cells"], 0)
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(board, original)

        # Interior change
        before = [["white"] * 5 for _ in range(5)]
        after = copy.deepcopy(before)
        after[2][2] = "red"
        before_orig = copy.deepcopy(before)
        after_orig = copy.deepcopy(after)
        result = audit_transition(before, after)
        self.assertEqual(result["status"], "INTERIOR_CHANGE_REQUIRES_REVIEW")
        self.assertEqual(result["interior_changes"], 1)
        self.assertEqual(result["edge_changes"], 0)
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(before, before_orig)
        self.assertEqual(after, after_orig)

        # Edge-only change (not enough for suspicious)
        before = [["white"] * 5 for _ in range(5)]
        after = copy.deepcopy(before)
        after[0][0] = "green"
        result = audit_transition(before, after)
        self.assertEqual(result["status"], "EDGE_CHANGE_REQUIRES_REVIEW")
        self.assertEqual(result["edge_changes"], 1)
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["game_taps_enabled"])

        # Suspicious uniform edge
        before = [["white"] * 5 for _ in range(5)]
        after = copy.deepcopy(before)
        after[0][0] = after[0][1] = after[0][2] = "green"
        result = audit_transition(before, after)
        self.assertEqual(result["status"], "SUSPICIOUS_EDGE_ONLY_CHANGE")
        self.assertTrue(result["uniform_edge_replacement"])
        self.assertFalse(result["transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["game_taps_enabled"])

    def test_none_cells_accepted_as_empty(self):
        board = [[None, "red"], [None, None]]
        result = audit_transition(board, board)
        self.assertEqual(result["status"], "UNCHANGED")
        self.assertFalse(result["game_taps_enabled"])


if __name__ == "__main__":
    unittest.main()
