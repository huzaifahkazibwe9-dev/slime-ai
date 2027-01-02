#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining rgb_transition_audit.audit_rgb
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic RGB observations and boards. Does not enable
gameplay taps, does not invent human labels, and does not depend on private Level 39
fixtures. Confirms RGB transition audit remains advisory (visual_transition_verified,
tile_removals_verified and game_taps_enabled remain false), readiness assessment
stays diagnostic-only (game_taps_enabled and autonomous_play_ready false,
diagnostic_ready true on valid 35x35 state), occupancy provisional (verified=False),
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed TypeError/ValueError
on malformed inputs. Pure synthetic data only. Offline/advisory only.
"""

import copy
import unittest

from rgb_transition_audit import audit_rgb
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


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


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board with a few distinct regions and empties."""
    board = [["cyan"] * size for _ in range(size)]
    for r in range(2):
        for c in range(3):
            board[r][c] = "red"
    for r in range(5, 7):
        board[r][10] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for advisory chaining."""
    board = _make_synthetic_board(size)
    state = GameState(board=board)
    state.colour_mappings_verified = False
    shooter = Shooter(id="synth-rgb-1", color="red", ammo=5, accessible=True)
    state.shooters[shooter.id] = shooter
    return state


class RGBTransitionAuditReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.rgb_board = _make_synthetic_rgb_board()
        self.previous = _make_observation(self.rgb_board)
        self.current = _make_observation(copy.deepcopy(self.rgb_board))
        self.original_previous = copy.deepcopy(self.previous)
        self.original_current = copy.deepcopy(self.current)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain audit_rgb -> readiness.assess -> occupancy; confirm advisory only."""
        # 1. Run pure RGB transition audit on synthetic in-memory observations
        result = audit_rgb(self.previous, self.current, threshold=10.0)
        self.assertIsInstance(result, dict)
        self.assertIn(result.get("status"), (
            "NO_SIGNIFICANT_RGB_CHANGE",
            "EDGE_RGB_CHANGES_ONLY",
            "INTERIOR_RGB_CHANGES_DETECTED",
        ))
        self.assertFalse(result.get("visual_transition_verified", True))
        self.assertFalse(result.get("tile_removals_verified", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertIsInstance(result.get("changed_cells"), int)
        self.assertIsInstance(result.get("changes"), list)

        # Inputs not mutated
        self.assertEqual(self.previous, self.original_previous)
        self.assertEqual(self.current, self.original_current)

        # 2. Chain to readiness assessment with incomplete evidence
        # Derive a minimal incomplete advisory dict from the RGB result
        audit_dict = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "rgb_transition_status": result.get("status"),
        }
        calibration_dict = {}
        identity_dict = {}
        firing = {
            "actual_firing_verified": False,
            "game_taps_enabled": False,
            "rgb_audit_run": True,
        }
        readiness = assess(self.state, audit_dict, calibration_dict, identity_dict, firing)
        self.assertIsInstance(readiness, dict)
        self.assertFalse(readiness.get("game_taps_enabled", True))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertIn("checks", readiness)
        self.assertFalse(readiness["checks"].get("actual_firing_verified", True))
        self.assertFalse(readiness["checks"].get("colour_mappings_gameplay_verified", True))

        # 3. Chain to provisional occupancy
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertEqual(occupancy.get("height"), 35)
        self.assertFalse(occupancy.get("verified", True))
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
            audit_rgb(None, self.current)
        with self.assertRaises((TypeError, ValueError)):
            audit_rgb(self.previous, None)
        with self.assertRaises((TypeError, ValueError)):
            audit_rgb(self.previous, self.current, threshold="bad")
        bad_obs = {"image_size": [1, 1], "grid_size": [1, 1], "bounds": [0, 0, 1, 1], "raw_rgb": "not-a-list"}
        with self.assertRaises((TypeError, ValueError)):
            audit_rgb(bad_obs, bad_obs)
        with self.assertRaises((TypeError, ValueError)):
            assess(None, {}, {}, {}, {})
        with self.assertRaises((TypeError, ValueError)):
            build_occupancy_mask(None)


if __name__ == "__main__":
    unittest.main()
