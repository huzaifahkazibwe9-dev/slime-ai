#!/usr/bin/env python3
"""Additional synthetic offline safety confirmation for remaining advisory modules.

Confirms that key modules keep game_taps_enabled and gameplay_verified false
on pure in-memory synthetic data. No private fixtures. Offline/advisory only.
"""

import unittest
import copy

from game_state import GameState
from occupancy_mask import build_occupancy_mask
import main


class SyntheticSafetyConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.board = [["red", None], [None, "blue"]]
        self.original = copy.deepcopy(self.board)
        self.state = GameState(board=self.board)

    def test_occupancy_and_main_flags_remain_safe(self):
        occupancy = build_occupancy_mask(self.board)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.board, self.original)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_game_state_construction_does_not_enable_taps(self):
        self.assertFalse(getattr(self.state, "game_taps_enabled", False))
        self.assertFalse(getattr(self.state, "gameplay_verified", False))
        # Confirm inputs not mutated unexpectedly
        self.assertEqual(self.state.board, self.board)

    def test_fail_closed_on_bad_board_for_occupancy(self):
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([])
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask([[]])


if __name__ == "__main__":
    unittest.main()
