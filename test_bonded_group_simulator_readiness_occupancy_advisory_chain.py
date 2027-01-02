#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining bonded_group_simulator.simulate_bonded_group
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms bonded-group simulation remains advisory (no gameplay_verified or
game_taps_enabled claimed; status is structural only), readiness assessment
stays diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true on valid 35x35 state), occupancy provisional
(verified=False), inputs not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed inputs.
Pure in-memory synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from bonded_group_simulator import simulate_bonded_group
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_bonded_state(size=35):
    """Minimal valid 35x35 GameState with a two-member bonded group for advisory chaining."""
    board = [["cyan"] * size for _ in range(size)]
    # Leave a small cyan region that the group can interact with
    board[0][0] = "cyan"
    board[0][1] = "cyan"
    board[1][0] = "cyan"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    s1 = Shooter(
        "synth-bg-1",
        "cyan",
        3,
        "right",
        -1,
        0,
        accessible=True,
        group_id="BG-SYNTH",
    )
    s2 = Shooter(
        "synth-bg-2",
        "cyan",
        2,
        "right",
        -1,
        1,
        accessible=True,
        group_id="BG-SYNTH",
    )
    state.shooters[s1.id] = s1
    state.shooters[s2.id] = s2
    return state


class BondedGroupSimulatorReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_bonded_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [["cyan"] * 35 for _ in range(35)]
        self.occupancy_board[0][0] = None
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_bonded_group_simulator_readiness_occupancy_advisory_chain(self):
        """Chain simulate_bonded_group -> readiness assess -> occupancy on pure synthetic data.

        Confirms advisory flags stay false, inputs are not mutated, occupancy is
        provisional, and GAME_TAPS_ENABLED remains False.
        """
        # 1. Bonded-group simulation on synthetic state (advisory only)
        result = simulate_bonded_group(self.state, "synth-bg-1")
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertIn(result.get("status"), ("SIMULATED", "GROUP_NOT_SELECTABLE"))
        self.assertFalse(result.get("gameplay_verified", True))
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertIsInstance(result.get("shooter_ids"), list)

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)

        # 2. Derive incomplete advisory dict and chain to readiness
        firing = {
            "status": result.get("status"),
            "shooter_ids": result.get("shooter_ids"),
            "actual_firing_verified": False,
            "gameplay_access_enabled": False,
            # deliberately incomplete — no verification flags that would unlock play
        }
        audit_dict = {}  # incomplete evidence
        calibration_dict = {}
        identity = {}
        readiness = assess(self.state, audit_dict, calibration_dict, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        # With 35x35 and valid state, diagnostic_ready can be true while still not play-ready
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))  # provisional
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Occupancy board not mutated
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Inputs not mutated after full chain
        self.assertEqual(self.state.board, self.original_state.board)

        # Safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Confirm fail-closed TypeError/ValueError on malformed inputs."""
        with self.assertRaises((TypeError, ValueError)):
            simulate_bonded_group(None, "synth-bg-1")
        with self.assertRaises((TypeError, ValueError)):
            simulate_bonded_group(self.state, None)
        with self.assertRaises((TypeError, ValueError)):
            simulate_bonded_group(self.state, True)
        with self.assertRaises((TypeError, ValueError)):
            simulate_bonded_group(self.state, "")
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
