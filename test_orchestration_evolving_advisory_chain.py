#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression for orchestration evolving-board diagnostics.

Uses only pure in-memory synthetic GameState. Does not load private Level 39
fixtures, does not enable gameplay taps, and never claims verification.
"""

import copy
import unittest

from occupancy_mask import build_occupancy_mask
from orchestration import (
    run_evolving_board_diagnostic,
    run_capacity_aware_evolving_diagnostic,
)
from game_state import GameState, Shooter
import main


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


class OrchestrationEvolvingAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = [
            ["cyan", None],
            [None, "cyan"],
        ]
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def test_synthetic_evolving_board_diagnostic_advisory_chain(self):
        """Extend synthetic offline pipeline with run_evolving_board_diagnostic
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report (evidence_verified, live_execution_allowed,
        gameplay_actions_performed and game_taps_enabled remain False,
        full_level_complete False), inputs not mutated, occupancy provisional,
        and fail-closed TypeError on invalid inputs.
        No private fixtures. Offline/advisory only.
        """
        result = run_evolving_board_diagnostic(self.state)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("full_level_complete", True))
        # Source state not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            {sid: (s.color, s.ammo) for sid, s in self.state.shooters.items()},
            {sid: (s.color, s.ammo) for sid, s in self.original_state.shooters.items()},
        )

        # Fail-closed on malformed inputs
        with self.assertRaises(TypeError):
            run_evolving_board_diagnostic(None)
        with self.assertRaises(TypeError):
            run_evolving_board_diagnostic("not-a-state")
        with self.assertRaises(TypeError):
            run_evolving_board_diagnostic(self.occupancy_board)

        # Advisory chain to occupancy_mask
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_synthetic_capacity_aware_evolving_diagnostic_advisory_chain(self):
        """Extend synthetic offline pipeline with run_capacity_aware_evolving_diagnostic
        chained to occupancy_mask on pure in-memory synthetic GameState.
        Confirms advisory report (evidence_verified, live_execution_allowed,
        gameplay_actions_performed and game_taps_enabled remain False,
        full_level_complete False, schedule_valid may be False), inputs not mutated,
        occupancy provisional, and fail-closed TypeError on invalid inputs.
        No private fixtures. Offline/advisory only.
        """
        result = run_capacity_aware_evolving_diagnostic(self.state)
        self.assertIsInstance(result, dict)
        self.assertFalse(result.get("evidence_verified", True))
        self.assertFalse(result.get("live_execution_allowed", True))
        self.assertFalse(result.get("gameplay_actions_performed", True))
        self.assertFalse(result.get("game_taps_enabled", True))
        self.assertFalse(result.get("full_level_complete", True))
        # Source state not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            {sid: (s.color, s.ammo) for sid, s in self.state.shooters.items()},
            {sid: (s.color, s.ammo) for sid, s in self.original_state.shooters.items()},
        )

        # Fail-closed on malformed inputs
        with self.assertRaises(TypeError):
            run_capacity_aware_evolving_diagnostic(None)
        with self.assertRaises(TypeError):
            run_capacity_aware_evolving_diagnostic("not-a-state")

        # Advisory chain to occupancy_mask
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertIsInstance(occupancy, dict)
        self.assertFalse(occupancy.get("verified", True))
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))
        self.assertEqual(self.occupancy_board, self.original_occupancy)

        # Global safety flag remains disabled
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
