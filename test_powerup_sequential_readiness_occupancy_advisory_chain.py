#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining powerup_planner.evaluate_powerup_candidates
to sequential_firing_simulator.simulate_sequence to readiness_coordinator.assess
and occupancy_mask.build_occupancy_mask.

Uses only in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures.
Confirms power-up evaluation remains advisory (no game actions, state and
inventory unchanged), sequential simulation uses a private copy (original
board unchanged), readiness assessment stays diagnostic-only, occupancy is
provisional, inputs are not mutated, GAME_TAPS_ENABLED remains False, and
fail-closed TypeError/ValueError on malformed inputs.
"""

import copy
import unittest

from game_state import GameState, Shooter
from powerups import PowerUpInventory
from powerup_planner import evaluate_powerup_candidates
from sequential_firing_simulator import simulate_sequence
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
import main


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for power-up evaluation and readiness."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[0][1] = "red"
    board[1][0] = "blue"
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-pu-seq-1", color="cyan", ammo=4, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


def _make_synthetic_board(size=6):
    """Minimal valid rectangular board for sequential simulation."""
    return [["red" if (r + c) % 2 == 0 else "blue" for c in range(size)] for r in range(size)]


def _make_synthetic_shooters():
    """Minimal valid shooter sequence (top-down)."""
    return [
        {"direction": "top_down", "lane": 0, "colour": "red", "ammo": 2},
        {"direction": "top_down", "lane": 1, "colour": "blue", "ammo": 1},
    ]


class PowerUpSequentialReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state_board = copy.deepcopy(self.state.board)
        self.inventory = PowerUpInventory(
            gold=40,
            prices={"angel_slime": 10, "extra_tray": 5},
            charges={"angel_slime": 1, "extra_tray": 0},
        )
        self.original_gold = self.inventory.gold
        self.original_charges = copy.deepcopy(self.inventory.charges)
        self.seq_board = _make_synthetic_board()
        self.original_seq_board = copy.deepcopy(self.seq_board)
        self.shooters = _make_synthetic_shooters()
        self.original_shooters = copy.deepcopy(self.shooters)
        self.occupancy_board = [
            ["cyan", None, "red"],
            [None, "blue", None],
            ["cyan", None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_powerup_sequential_readiness_occupancy_advisory_chain(self):
        """Chain power-up evaluation to sequential simulation to readiness to occupancy
        on pure in-memory synthetic data.

        Confirms evaluation is advisory (game_action_performed false, state and
        inventory unchanged), simulation uses private copy (original board unchanged),
        readiness remains diagnostic-only (game_taps_enabled and autonomous_play_ready
        false, diagnostic_ready true), occupancy provisional (verified=False),
        inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed
        TypeError/ValueError on malformed inputs.
        """
        # 1. Power-up candidate evaluation (advisory only)
        pu_report = evaluate_powerup_candidates(self.state, self.inventory)
        self.assertIsInstance(pu_report, dict)
        self.assertTrue(pu_report.get("eligible", False))
        self.assertFalse(pu_report.get("game_action_performed", True))
        self.assertTrue(pu_report.get("state_unchanged", False))
        self.assertTrue(pu_report.get("inventory_unchanged", False))
        self.assertIn("candidates", pu_report)
        self.assertEqual(self.state.board, self.original_state_board)
        self.assertEqual(self.inventory.gold, self.original_gold)
        self.assertEqual(self.inventory.charges, self.original_charges)

        # 2. Sequential firing simulation (advisory, private copy)
        seq_report = simulate_sequence(self.seq_board, self.shooters)
        self.assertIsInstance(seq_report, dict)
        self.assertGreaterEqual(seq_report.get("shooters_simulated", 0), 1)
        self.assertEqual(self.seq_board, self.original_seq_board)
        self.assertEqual(self.shooters, self.original_shooters)

        # 3. Feed a derived incomplete advisory dict into readiness (diagnostic only)
        firing = {
            "powerup_evaluation_advisory": True,
            "candidates_count": len(pu_report.get("candidates", [])),
            "sequential_shooters_simulated": seq_report.get("shooters_simulated", 0),
            "eligible": pu_report.get("eligible"),
            # deliberately incomplete — no verification flags
        }
        audit = {}  # incomplete evidence
        calibration = {}
        identity = {}
        readiness = assess(self.state, audit, calibration, identity, firing)
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness["diagnostic_ready"])
        self.assertFalse(readiness["game_taps_enabled"])
        self.assertFalse(readiness["autonomous_play_ready"])
        self.assertEqual(self.state.board, self.original_state_board)

        # 4. Occupancy mask on independent synthetic board (provisional)
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Safety invariant
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_fail_closed_on_malformed_inputs(self):
        """Fail-closed TypeError/ValueError before any side effects."""
        with self.assertRaises((TypeError, ValueError)):
            evaluate_powerup_candidates(None, self.inventory)
        # Inventory that is not a PowerUpInventory returns an advisory invalid-state dict
        # rather than raising; still fail-closed (no side effects, no eligibility).
        bad_inv_result = evaluate_powerup_candidates(self.state, None)
        self.assertIsInstance(bad_inv_result, dict)
        self.assertFalse(bad_inv_result.get("eligible", True))
        self.assertFalse(bad_inv_result.get("game_action_performed", True))
        self.assertEqual(bad_inv_result.get("reason"), "INVALID_RESOURCE_STATE")

        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(None, self.shooters)
        with self.assertRaises((TypeError, ValueError)):
            simulate_sequence(self.seq_board, None)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask("not-a-board")

        # No mutations after failed calls
        self.assertEqual(self.state.board, self.original_state_board)
        self.assertEqual(self.inventory.gold, self.original_gold)
        self.assertEqual(self.seq_board, self.original_seq_board)
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
