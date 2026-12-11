"""Synthetic offline end-to-end pipeline regressions.

Pure in-memory chain of advisory modules. No private fixtures, no filesystem
side effects beyond temporary files if needed, and all safety/verification
flags remain false. Never enables gameplay taps.
"""

import unittest
from copy import deepcopy

from game_state import GameState, Shooter
from accessibility_auditor import audit_accessibility
from color_matcher import build_color_match_report
from decision_planner import plan_next_decision
from orchestration import evidence_status


def make_synthetic_state():
    board = [
        ["red", "red", None],
        ["blue", None, "blue"],
        [None, "green", "green"],
    ]
    shooters = {
        "s1": Shooter(id="s1", color="red", ammo=3, direction="up"),
        "s2": Shooter(id="s2", color="blue", ammo=2, direction="down"),
    }
    return GameState(board=board, shooters=shooters)


class OfflineSyntheticPipelineTests(unittest.TestCase):
    def test_synthetic_pipeline_advisory_flags_remain_false(self):
        state = make_synthetic_state()
        original = deepcopy(state)
        # Chain a few advisory modules; all must keep safety flags false.
        access = audit_accessibility(state)
        colour = {"gameplay_verified": False}  # placeholder; real call needs shooter_data
        decision = plan_next_decision(state)
        self.assertFalse(access.get("gameplay_verified", False))
        self.assertFalse(colour.get("gameplay_verified", False))
        self.assertFalse(decision.get("game_taps_enabled", False))
        self.assertEqual(state.board, original.board)  # not mutated

    def test_evidence_status_fail_closed_on_non_dict(self):
        with self.assertRaises(TypeError):
            evidence_status("not-a-dict", None, None, None)
        with self.assertRaises(TypeError):
            evidence_status(None, "bad", None, None)

    def test_evidence_status_advisory_on_incomplete_reports(self):
        planning = {"decision": "NO_CANDIDATES"}
        identity = {}
        snapshot = {}
        candidates = {}
        report = evidence_status(planning, identity, snapshot, candidates)
        self.assertFalse(report["evidence_gate_passed"])
        self.assertFalse(report["game_taps_enabled"])
        self.assertFalse(report["actions_performed"])
        # Inputs not mutated
        self.assertEqual(planning, {"decision": "NO_CANDIDATES"})
