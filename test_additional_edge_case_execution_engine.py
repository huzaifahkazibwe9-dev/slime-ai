#!/usr/bin/env python3
"""Additional edge-case regressions for execution_engine dry-run and multi-batch paths.

Covers fail-closed TypeError/ValueError on malformed inputs, explicit advisory
flags (gameplay_verified=False, game_taps_enabled=False, live_execution_allowed=False,
gameplay_actions_performed=False), and pure synthetic unmutated source state.
GAME_TAPS_ENABLED remains False. Offline/advisory only. No private fixtures.
"""

import copy
import unittest

from game_state import GameState, Shooter
from execution_engine import run_dry_simulation, run_multi_batch_schedule
import main


def _make_synthetic_state():
    """Minimal valid board with one accessible shooter for dry-run paths."""
    board = [
        ["red", None, None],
        [None, None, None],
        [None, None, None],
    ]
    shooter = Shooter(
        id="R1",
        color="red",
        ammo=2,
        direction="right",
        x=-1,
        y=0,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    return state


class ExecutionEngineAdditionalEdgeCases(unittest.TestCase):
    def test_run_dry_simulation_rejects_non_gamestate(self):
        for bad in (None, "state", 1, True, {}, [], object()):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    run_dry_simulation(bad)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_run_dry_simulation_rejects_bad_max_candidates(self):
        state = _make_synthetic_state()
        for bad in (True, False, 0, -1, 1.5, "3", None, [], {}):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    run_dry_simulation(state, max_candidates=bad)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_run_dry_simulation_valid_path_advisory_flags_and_unmutated(self):
        state = _make_synthetic_state()
        board_before = copy.deepcopy(state.board)
        ammo_before = state.shooters["R1"].ammo
        report = run_dry_simulation(state)

        self.assertIn(report["status"], ("SIMULATED", "NO_LEGAL_BATCH"))
        self.assertFalse(report["evidence_verified"])
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["live_execution_allowed"])
        self.assertFalse(report["gameplay_actions_performed"])
        self.assertTrue(report["source_state_unchanged"])
        self.assertEqual(state.board, board_before)
        self.assertEqual(state.shooters["R1"].ammo, ammo_before)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_run_multi_batch_schedule_rejects_non_gamestate(self):
        for bad in (None, "state", 1, True, {}, []):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(TypeError):
                    run_multi_batch_schedule(bad, batches=[])
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_run_multi_batch_schedule_empty_batches_advisory_flags(self):
        state = _make_synthetic_state()
        board_before = copy.deepcopy(state.board)
        ammo_before = state.shooters["R1"].ammo
        report = run_multi_batch_schedule(state, batches=[])

        self.assertFalse(report.get("evidence_verified", True))
        self.assertFalse(report.get("gameplay_verified", True))
        self.assertFalse(report.get("game_taps_enabled", True))
        self.assertFalse(report.get("live_execution_allowed", True))
        self.assertFalse(report.get("gameplay_actions_performed", True))
        self.assertTrue(report.get("source_state_unchanged", False))
        self.assertTrue(report.get("source_state_integrity_checked", False))
        self.assertEqual(state.board, board_before)
        self.assertEqual(state.shooters["R1"].ammo, ammo_before)
        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_invalid_gamestate_raises_value_error(self):
        # Non-rectangular / invalid board forces validation failure.
        board = [["red"], ["blue", "green"]]
        state = GameState(board=board)
        with self.assertRaises(ValueError):
            run_dry_simulation(state)
        with self.assertRaises(ValueError):
            run_multi_batch_schedule(state, batches=[])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
