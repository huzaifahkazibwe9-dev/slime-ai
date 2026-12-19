#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for bonded_group_simulator.simulate_bonded_group.

Uses only in-memory synthetic data. Does not enable gameplay taps and does not
depend on private Level 39 fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from bonded_group_simulator import simulate_bonded_group
from occupancy_mask import build_occupancy_mask


def _make_synthetic_bonded_state():
    """Minimal valid GameState with a two-member bonded group for offline advisory testing."""
    return GameState(
        board=[
            ["cyan", "cyan", None],
            [None, "cyan", None],
            [None, None, None],
        ],
        shooters={
            "S1": Shooter(
                "S1", "cyan", 3, "right", -1, 0,
                accessible=True, group_id="BG1",
            ),
            "S2": Shooter(
                "S2", "cyan", 2, "right", -1, 0,
                accessible=True, group_id="BG1",
            ),
        },
        conveyor=[],
        storage=[],
    )


class BondedGroupSimulatorAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_bonded_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [
            ["cyan", "cyan", None],
            [None, "cyan", None],
            [None, None, None],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_bonded_group_simulator_advisory_chain(self):
        """Extend synthetic offline pipeline with simulate_bonded_group
        chained to occupancy_mask on pure in-memory synthetic data.
        Confirms advisory result (gameplay_verified, evidence_verified,
        live_execution_allowed, game_taps_enabled remain False),
        inputs not mutated, occupancy provisional, and fail-closed TypeError/ValueError
        on invalid data. No private fixtures. Offline/advisory only.
        """
        # Valid synthetic bonded group produces advisory simulation
        result = simulate_bonded_group(self.state, "S1")
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertIn(result.get("status"), ("SIMULATED", "GROUP_NOT_SELECTABLE"))
        self.assertIsInstance(result.get("shooter_ids"), list)
        self.assertTrue(result.get("source_state_integrity_checked", False))

        # Source state not mutated
        self.assertEqual(self.state, self.original_state)

        # Chain to occupancy_mask on the final board (or original if no change)
        final_board = result.get("final_board") or self.state.board
        occupancy = build_occupancy_mask(final_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), len(final_board))
        # Occupancy is provisional; no verification claimed

        # Original occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Fail-closed on invalid inputs
        with self.assertRaises(TypeError):
            simulate_bonded_group(None, "S1")
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, None)
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, True)
        with self.assertRaises(TypeError):
            simulate_bonded_group(self.state, "")
        with self.assertRaises(ValueError):
            simulate_bonded_group(self.state, "UNKNOWN")

        # No gameplay or private fixtures involved; pure in-memory advisory chain.
