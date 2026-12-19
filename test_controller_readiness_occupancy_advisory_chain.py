#!/usr/bin/env python3
"""Synthetic offline advisory-chain regression chaining controller.SlimeController.status
to readiness_coordinator.assess and occupancy_mask.build_occupancy_mask.

Uses only pure in-memory synthetic data. Does not enable gameplay taps, does not
invent human labels, and does not depend on private Level 39 fixtures. Confirms
controller status remains advisory (tap_enabled, gameplay_ready, touch_injection,
gameplay_actions_performed remain False; plan_available only when evidence-gated
and live actions disabled), readiness diagnostic-only, occupancy provisional,
inputs not mutated, GAME_TAPS_ENABLED remains False, and fail-closed on malformed
inputs.
Pure synthetic data only. Offline/advisory only.
"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from controller import SlimeController
from readiness_coordinator import assess
from occupancy_mask import build_occupancy_mask
from game_state import GameState, Shooter
import main


def _make_synthetic_board(size=35):
    """Minimal valid 35x35 colour board fully occupied so remaining_pixels == 1225."""
    board = [["cyan"] * size for _ in range(size)]
    board[0][0] = "red"
    board[1][1] = "blue"
    return board


def _make_synthetic_state(size=35):
    """Minimal valid 35x35 GameState for readiness assessment."""
    board = _make_synthetic_board(size)
    shooter = Shooter(
        id="synth-ctrl-1",
        color="red",
        ammo=3,
        accessible=True,
    )
    state = GameState(board=board, shooters={shooter.id: shooter})
    state.colour_mappings_verified = False
    return state


class ControllerReadinessOccupancyAdvisoryChainTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmpdir.name)
        # Minimal synthetic orchestration report that does not claim verification
        self.report = {
            "decision": "NO_PLAN_AVAILABLE",
            "evidence": {"evidence_gate_passed": False},
            "planner": {},
        }
        (self.data_dir / "orchestration_latest.json").write_text(
            json.dumps(self.report), encoding="utf-8"
        )
        self.controller = SlimeController(data_dir=self.data_dir)
        self.original_report = copy.deepcopy(self.report)
        self.state = _make_synthetic_state()
        self.original_state = copy.deepcopy(self.state)
        self.occupancy_board = _make_synthetic_board()
        self.original_occupancy = copy.deepcopy(self.occupancy_board)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_advisory_chain_preserves_safety_and_provisional_status(self):
        """Chain controller.status -> readiness.assess -> occupancy."""
        # 1. Controller status remains advisory
        status = self.controller.status()
        self.assertIsInstance(status, dict)
        self.assertFalse(status["tap_enabled"])
        self.assertFalse(status["gameplay_ready"])
        self.assertFalse(status["touch_injection"])
        self.assertFalse(status["gameplay_actions_performed"])
        self.assertFalse(status["plan_available"])
        self.assertEqual(status["mode"], "PLAN_ONLY")
        self.assertEqual(status["decision"], "NO_PLAN_AVAILABLE")
        self.assertFalse(status["evidence_gate_passed"])

        # 2. Chain to diagnostic-only readiness
        audit = {
            "initial_occupancy_user_confirmed": False,
            "colour_classification_verified": False,
            "shooter_capture_provenance_verified": False,
        }
        readiness = assess(self.state, audit, {}, {}, {})
        self.assertIsInstance(readiness, dict)
        self.assertTrue(readiness.get("diagnostic_ready", False))
        self.assertFalse(readiness.get("autonomous_play_ready", True))
        self.assertFalse(readiness.get("game_taps_enabled", False))
        self.assertFalse(readiness.get("gameplay_verified", False))
        self.assertFalse(readiness.get("live_execution_allowed", False))

        # 3. Occupancy mask remains provisional
        occupancy = build_occupancy_mask(self.occupancy_board)
        self.assertFalse(occupancy["verified"])
        self.assertEqual(occupancy["width"], 35)
        self.assertEqual(occupancy["height"], 35)
        self.assertFalse(occupancy.get("game_taps_enabled", False))
        self.assertFalse(occupancy.get("gameplay_verified", False))

        # Inputs not mutated
        self.assertEqual(self.state.board, self.original_state.board)
        self.assertEqual(
            {sid: (s.ammo, s.color, list(s.bonded_ids))
             for sid, s in self.state.shooters.items()},
            {sid: (s.ammo, s.color, list(s.bonded_ids))
             for sid, s in self.original_state.shooters.items()},
        )
        self.assertEqual(self.occupancy_board, self.original_occupancy)
        # Report file unchanged
        reloaded = json.loads((self.data_dir / "orchestration_latest.json").read_text())
        self.assertEqual(reloaded, self.original_report)

        self.assertFalse(main.GAME_TAPS_ENABLED)
        self.assertFalse(self.controller.tap_enabled)

    def test_fail_closed_on_malformed_inputs(self):
        """Malformed assess / occupancy / controller inputs fail closed."""
        with self.assertRaises(TypeError):
            assess("not-a-state", {}, {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, "not-dict", {}, {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, "not-dict", {}, {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, {}, "not-dict", {})
        with self.assertRaises(TypeError):
            assess(self.state, {}, {}, {}, "not-dict")

        with self.assertRaises(TypeError):
            build_occupancy_mask("not-a-board")
        with self.assertRaises(ValueError):
            build_occupancy_mask([])

        with self.assertRaises(TypeError):
            SlimeController(data_dir=123)

        self.assertFalse(main.GAME_TAPS_ENABLED)

    def test_status_never_promotes_external_readiness_flags(self):
        """Even if the orchestration report claims readiness, status stays advisory."""
        optimistic = {
            "decision": "VERIFIED_PLAN_AVAILABLE_BUT_LIVE_ACTIONS_DISABLED",
            "evidence": {"evidence_gate_passed": True},
            "planner": {"recommended_group": ["S1"]},
        }
        (self.data_dir / "orchestration_latest.json").write_text(
            json.dumps(optimistic), encoding="utf-8"
        )
        status = self.controller.status()
        self.assertTrue(status["plan_available"])
        self.assertFalse(status["tap_enabled"])
        self.assertFalse(status["gameplay_ready"])
        self.assertFalse(status["touch_injection"])
        self.assertFalse(status["gameplay_actions_performed"])
        self.assertFalse(main.GAME_TAPS_ENABLED)


if __name__ == "__main__":
    unittest.main()
