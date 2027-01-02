#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for rgb_transition_audit.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from rgb_transition_audit import audit_rgb
from occupancy_mask import build_occupancy_mask


def _make_synthetic_rgb_board(size=4, rgb=(200, 200, 200)):
    """Minimal valid rectangular RGB board."""
    return [[list(rgb) for _ in range(size)] for _ in range(size)]


def _make_observation(board, size=(1080, 2220), grid=None):
    if grid is None:
        grid = [len(board), len(board[0])]
    return {
        "image_size": list(size),
        "grid_size": list(grid),
        "bounds": [0, 0, 100, 100],
        "raw_rgb": board,
    }


class RGBTransitionAuditAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.board = _make_synthetic_rgb_board()
        self.previous = _make_observation(self.board)
        self.current = _make_observation(copy.deepcopy(self.board))
        self.original_previous = copy.deepcopy(self.previous)
        self.original_current = copy.deepcopy(self.current)
        # Colour board for occupancy chain (independent of RGB)
        self.colour_board = [["cyan", None, "cyan", None],
                             [None, "cyan", None, "cyan"],
                             ["cyan", None, "cyan", None],
                             [None, "cyan", None, "cyan"]]
        self.original_colour = copy.deepcopy(self.colour_board)

    def test_synthetic_rgb_transition_audit_advisory_chain(self):
        """Extend synthetic offline pipeline with rgb_transition_audit.audit_rgb
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory report (visual_transition_verified and tile_removals_verified
        remain False, game_taps_enabled False), inputs not mutated, occupancy
        provisional, and fail-closed TypeError/ValueError on invalid data.
        No private fixtures. Offline/advisory only.
        """
        # Unchanged board produces no significant change
        result = audit_rgb(self.previous, self.current)
        self.assertEqual(result["status"], "NO_SIGNIFICANT_RGB_CHANGE")
        self.assertFalse(result["visual_transition_verified"])
        self.assertFalse(result["tile_removals_verified"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertEqual(result["changed_cells"], 0)

        # Interior change is detected but remains advisory
        changed_board = copy.deepcopy(self.board)
        changed_board[1][1] = [0, 255, 0]
        changed_obs = _make_observation(changed_board)
        result_change = audit_rgb(self.previous, changed_obs)
        self.assertEqual(result_change["status"], "INTERIOR_RGB_CHANGES_DETECTED")
        self.assertGreater(result_change["interior_changes"], 0)
        self.assertFalse(result_change["visual_transition_verified"])
        self.assertFalse(result_change["tile_removals_verified"])
        self.assertFalse(result_change["game_taps_enabled"])

        # Inputs are never mutated
        self.assertEqual(self.previous, self.original_previous)
        self.assertEqual(self.current, self.original_current)
        self.assertEqual(self.colour_board, self.original_colour)

        # Chain colour board to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.colour_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 4)
        self.assertEqual(occupancy["height"], 4)

        # Fail-closed checks
        with self.assertRaises((TypeError, ValueError)):
            audit_rgb(None, self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_rgb(self.previous, None)
        with self.assertRaises((TypeError, ValueError)):
            audit_rgb("not-a-dict", self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_rgb(self.previous, 123)
        with self.assertRaises((TypeError, ValueError)):
            audit_rgb(self.previous, self.current, threshold="bad")
        with self.assertRaises((TypeError, ValueError)):
            bad = copy.deepcopy(self.previous)
            bad["raw_rgb"] = "not-a-list"
            audit_rgb(bad, self.current)
        with self.assertRaises((TypeError, ValueError)):
            bad_rgb = copy.deepcopy(self.previous)
            bad_rgb["raw_rgb"][0][0] = [1, 2]  # invalid length
            audit_rgb(bad_rgb, self.current)


if __name__ == "__main__":
    unittest.main()
