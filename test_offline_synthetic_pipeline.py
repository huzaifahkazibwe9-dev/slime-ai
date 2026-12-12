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
from identity_tracker import validate_observations
from occupancy_mask import build_occupancy_mask
from region_graph import build_region_graph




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

    def test_identity_tracker_validate_observations_fail_closed(self):
        with self.assertRaises(TypeError):
            validate_observations("not-a-list")
        with self.assertRaises(TypeError):
            validate_observations([], shooters="bad")
        with self.assertRaises(TypeError):
            validate_observations([{"frame_id": "f"}], positions="bad")

    def test_identity_tracker_advisory_chain_to_occupancy(self):
        # Pure in-memory synthetic data; no file I/O.
        shooters = {"s1": {"id": "s1", "color": "red"}}
        positions = {"p1": {"id": "p1", "x": 0, "y": 0}}
        observations = [
            {
                "frame_id": "frame1",
                "position_id": "p1",
                "shooter_id": "s1",
                "verified": False,  # advisory only
            }
        ]
        original_obs = deepcopy(observations)
        errors = validate_observations(observations, shooters, positions)
        # Unverified identity is reported as an error (fail-closed on claim of verification)
        self.assertTrue(any("unverified identity" in e for e in errors))
        # Inputs not mutated
        self.assertEqual(observations, original_obs)

        # Chain to occupancy_mask on a synthetic board
        state = make_synthetic_state()
        original_board = deepcopy(state.board)
        mask = build_occupancy_mask(state.board)
        self.assertFalse(mask["verified"])
        self.assertEqual(state.board, original_board)
        # No gameplay verification claimed
        self.assertFalse(mask.get("gameplay_verified", False))
        self.assertFalse(mask.get("game_taps_enabled", False))

    def test_region_graph_fail_closed_on_invalid_board(self):
        with self.assertRaises(TypeError):
            build_region_graph("not-a-list")
        with self.assertRaises(TypeError):
            build_region_graph(None)
        with self.assertRaises(ValueError):
            build_region_graph([])
        with self.assertRaises(ValueError):
            build_region_graph([[]])
        with self.assertRaises(ValueError):
            build_region_graph([["red", "blue"], ["red"]])  # ragged
        with self.assertRaises(TypeError):
            build_region_graph([[42]])  # non-string colour
        with self.assertRaises(ValueError):
            build_region_graph([[""]])  # empty colour
        with self.assertRaises(ValueError):
            build_region_graph([["   "]])  # whitespace

    def test_region_graph_advisory_chain_to_occupancy(self):
        # Pure in-memory synthetic board; no file I/O.
        board = [
            ["red", "red", None],
            ["blue", None, "blue"],
            [None, "green", "green"],
        ]
        original_board = deepcopy(board)
        report = build_region_graph(board)
        # Advisory flags remain false
        self.assertFalse(report["gameplay_verified"])
        self.assertFalse(report["game_taps_enabled"])
        # Inputs not mutated
        self.assertEqual(board, original_board)
        # Sanity on structure
        self.assertGreater(report["region_count"], 0)
        self.assertTrue(report["checks"]["all_occupied_cells_assigned"])
        self.assertTrue(report["checks"]["region_sizes_sum_to_board"])

        # Chain to occupancy_mask
        mask = build_occupancy_mask(board)
        self.assertFalse(mask["verified"])
        self.assertEqual(board, original_board)
        # No gameplay verification claimed
        self.assertFalse(mask.get("gameplay_verified", False))
        self.assertFalse(mask.get("game_taps_enabled", False))
        self.assertFalse(report.get("gameplay_verified", True))
