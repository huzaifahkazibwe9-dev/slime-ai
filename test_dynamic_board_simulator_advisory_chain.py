#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for dynamic_board_simulator.simulate_dynamic_board.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from dynamic_board_simulator import simulate_dynamic_board
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter


def _make_synthetic_state():
    """Minimal valid GameState for offline advisory testing."""
    return GameState(
        board=[
            ["cyan", None],
            [None, "cyan"],
        ],
        shooters={
            "S1": Shooter(
                "S1", "cyan", 1, "right", -1, 0,
                accessible=False,
                group_id="S1",
            ),
        },
    )


class DynamicBoardSimulatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_dynamic_board_simulator_advisory_chain(self):
        """Extend synthetic offline pipeline with simulate_dynamic_board
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report (gameplay_verified, live_execution_allowed,
        gameplay_actions_performed and game_taps_enabled remain False,
        source_state_unchanged True), inputs not mutated, occupancy provisional,
        and fail-closed TypeError/ValueError on invalid inputs.
        No private fixtures. Offline/advisory only.
        """
        result = simulate_dynamic_board(self.state, "S1", max_shots=1)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["engine"], "build11ab_dynamic_board_simulator")
        self.assertFalse(result["gameplay_verified"])
        self.assertFalse(result["live_execution_allowed"])
        self.assertFalse(result["gameplay_actions_performed"])
        self.assertFalse(result["game_taps_enabled"])
        self.assertTrue(result["source_state_unchanged"])
        self.assertTrue(result["source_state_integrity_checked"])
        self.assertIsInstance(result["steps"], list)
        self.assertGreaterEqual(result["shots_attempted"], 0)
        self.assertEqual(result["shooter_id"], "S1")

        # Input state not mutated
        self.assertEqual(self.state, self.original_state)

        # Chain to occupancy_mask (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(occupancy["width"], 2)
        self.assertEqual(occupancy["height"], 2)
        self.assertGreaterEqual(occupancy["foreground_total"], 0)

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed checks
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board("not a GameState", "S1")
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(None, "S1")
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, True)  # bool shooter_id
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "")  # empty
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "UNKNOWN")
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "S1", max_shots=0)
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "S1", max_shots=True)
        with self.assertRaises((TypeError, ValueError)):
            simulate_dynamic_board(self.state, "S1", consume_state="yes")

        # Still no mutation after failures
        self.assertEqual(self.state, self.original_state)


if __name__ == "__main__":
    unittest.main()
